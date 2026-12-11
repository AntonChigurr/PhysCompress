"""Versioned serialization and standalone decoding. No optimizer dependency."""
from dataclasses import dataclass
from fractions import Fraction
import math
import struct
import time
import zlib

import zstandard as zstd

from .verify import canonical_event

VERSION = 1
MAX_BITS = 32
MAX_FILE = 256 * 1024 * 1024
HEADER = struct.Struct("<4sBBQQ6d3B")
RAW_HEADER = struct.Struct("<4sBQQ")
RAW_MAGIC = b"PCRW"
MAGIC = b"PHYC"
ZSTD_MAGIC = bytes.fromhex("28b52ffd")
EVENT = struct.Struct("<BI")
COUNT = struct.Struct("<I")
CRC = struct.Struct("<I")
F64 = struct.Struct("<ddd")
F32 = struct.Struct("<fff")
RAW, PACKED, FLOAT32 = range(3)
ADAPTIVE, FIXED, SINGLE = range(3)


@dataclass(frozen=True)
class Domains:
    centers: tuple[float, float, float] = (0.0, 0.0, 0.0)
    scales: tuple[float, float, float] = (24.0, 4.0, 4.0)

    def __post_init__(self):
        if len(self.centers) != 3 or len(self.scales) != 3:
            raise ValueError("three coordinate domains required")
        if not all(
            math.isfinite(c) and math.isfinite(s) and 0 < s <= 1024 and
            -700 <= c - s < c + s <= 700 for c, s in zip(self.centers, self.scales)
        ):
            raise ValueError("invalid quantization domains")


@dataclass
class Size:
    header: int = 0
    event_metadata: int = 0
    bit_width_metadata: int = 0
    payload: int = 0
    lossless_fallback: int = 0
    raw_payload: int = 0

    @property
    def total(self):
        return sum(vars(self).values())


def midpoint_code(value, center, scale, width):
    if not 0 <= width <= MAX_BITS or not math.isfinite(value):
        raise ValueError("invalid coordinate or width")
    if not center - scale <= value <= center + scale:
        raise ValueError("coordinate outside quantization domain")
    # Exact cell selection for the binary64 coordinate supplied to the quantizer.
    cells = 1 << width
    if value == center + scale:
        return cells - 1
    delta = Fraction(value) - Fraction(center) + Fraction(scale)
    code = (delta * cells) // (2 * Fraction(scale))
    return min(cells - 1, max(0, code))


def midpoint_value(code, center, scale, width):
    if not 0 <= width <= MAX_BITS or not 0 <= code < 1 << width:
        raise ValueError("invalid quantization code")
    return center + scale * (math.ldexp(2 * code + 1, -width) - 1)


def pack(values, widths):
    out = bytearray()
    hold = pending = 0
    for value, width in zip(values, widths, strict=True):
        if not 0 <= width <= MAX_BITS or not 0 <= value < (1 << width):
            raise ValueError("invalid bit field")
        hold = (hold << width) | value
        pending += width
        while pending >= 8:
            pending -= 8
            out.append(hold >> pending)
            hold &= (1 << pending) - 1
    if pending:
        out.append(hold << (8 - pending))
    return bytes(out)


def unpack(data, widths):
    if any(not 0 <= w <= MAX_BITS for w in widths) or len(data) != (sum(widths) + 7) // 8:
        raise ValueError("invalid bitstream length or widths")
    values = []
    hold = pending = pos = 0
    for width in widths:
        while pending < width:
            hold = (hold << 8) | data[pos]
            pos += 1
            pending += 8
        pending -= width
        values.append(hold >> pending)
        hold &= (1 << pending) - 1
    if hold:
        raise ValueError("nonzero bitstream padding")
    return values


def transformed(event):
    return [v for q, x, y in event for v in (math.log(q), x, y)]


def packed_payload(values, widths, domains):
    return pack(
        [midpoint_code(v, domains.centers[i % 3], domains.scales[i % 3], w)
         for i, (v, w) in enumerate(zip(values, widths, strict=True))], widths
    )


def decoded_payload(payload, widths, domains):
    values = []
    for i, (code, w) in enumerate(zip(unpack(payload, widths), widths, strict=True)):
        v = midpoint_value(code, domains.centers[i % 3], domains.scales[i % 3], w)
        values.append(math.exp(v) if i % 3 == 0 else v)
    return canonical_event(list(zip(values[::3], values[1::3], values[2::3], strict=True)))


def float_payload(event, layout):
    return b"".join(layout.pack(*particle) for particle in event)


def decode_float(payload, layout):
    return canonical_event(tuple(layout.iter_unpack(payload)))


def seal(buffer):
    return buffer + CRC.pack(zlib.crc32(buffer))


def raw_encode(events, event_seconds=None):
    events = tuple(map(canonical_event, events))
    out = bytearray(RAW_HEADER.pack(RAW_MAGIC, VERSION, len(events), sum(map(len, events))))
    for event in events:
        start = time.perf_counter() if event_seconds is not None else 0
        out.extend(COUNT.pack(len(event)))
        out.extend(float_payload(event, F64))
        if event_seconds is not None:
            event_seconds.append(time.perf_counter() - start)
    accounting = Size(header=RAW_HEADER.size + CRC.size, event_metadata=COUNT.size * len(events),
                      raw_payload=F64.size * sum(map(len, events)))
    return seal(bytes(out)), accounting


def encode_records(records, domains, mode=ADAPTIVE, fixed=(0, 0, 0)):
    records = tuple(records)
    if mode not in (ADAPTIVE, FIXED, SINGLE) or len(fixed) != 3:
        raise ValueError("invalid file mode")
    if (mode == ADAPTIVE and any(fixed)) or (mode == SINGLE and len(set(fixed)) != 1):
        raise ValueError("inconsistent global widths")
    if any(not 0 <= w <= MAX_BITS for w in fixed):
        raise ValueError("invalid global widths")
    out = bytearray(HEADER.pack(MAGIC, VERSION, mode, len(records),
                                sum(n for _, n, _, _ in records), *domains.centers,
                                *domains.scales, *fixed))
    size = Size(header=HEADER.size + CRC.size - 3, bit_width_metadata=3)
    for tag, count, widths, payload in records:
        out.extend(EVENT.pack(tag, count))
        size.event_metadata += EVENT.size
        if tag == PACKED and mode == ADAPTIVE:
            metadata = pack(widths, [6] * (3 * count))
            out.extend(metadata)
            size.bit_width_metadata += len(metadata)
        out.extend(payload)
        if tag == RAW:
            size.lossless_fallback += len(payload)
        else:
            size.payload += len(payload)
    data = seal(bytes(out))
    if size.total != len(data):
        raise RuntimeError("size accounting mismatch")
    return data, size


class Reader:
    def __init__(self, data):
        self.data = memoryview(data)
        self.pos = 0

    def take(self, count):
        if count < 0 or self.pos + count > len(self.data):
            raise ValueError("truncated or invalid record")
        start = self.pos
        self.pos += count
        return self.data[start:self.pos]

    def fields(self, layout):
        return layout.unpack(self.take(layout.size))


def zstd_wrap(data, level=3):
    return zstd.ZstdCompressor(level=level, write_checksum=True).compress(data)


def decode_file(data, event_seconds=None):
    if data.startswith(ZSTD_MAGIC):
        try:
            expected = zstd.frame_content_size(data)
            if expected < 0 or expected > MAX_FILE:
                raise ValueError("unsupported zstandard frame size")
            data = zstd.ZstdDecompressor().decompress(data, allow_extra_data=False)
        except zstd.ZstdError as exc:
            raise ValueError("invalid zstandard stream") from exc
    if len(data) > MAX_FILE or len(data) < CRC.size + 5:
        raise ValueError("invalid file size")
    body = memoryview(data)[:-CRC.size]
    if CRC.unpack_from(data, len(body))[0] != zlib.crc32(body):
        raise ValueError("checksum mismatch")
    reader = Reader(body)
    if data.startswith(RAW_MAGIC):
        _, version, events, particles = reader.fields(RAW_HEADER)
        if version != VERSION or events > len(body) // COUNT.size:
            raise ValueError("invalid raw header")
        result = []
        for _ in range(events):
            start = time.perf_counter() if event_seconds is not None else 0
            result.append(decode_float(reader.take(reader.fields(COUNT)[0] * F64.size), F64))
            if event_seconds is not None:
                event_seconds.append(time.perf_counter() - start)
        result = tuple(result)
    elif data.startswith(MAGIC):
        _, version, mode, events, particles, *params = reader.fields(HEADER)
        domains = Domains(tuple(params[:3]), tuple(params[3:6]))
        fixed = tuple(params[6:])
        if (version != VERSION or mode not in (ADAPTIVE, FIXED, SINGLE) or
                events > len(body) // EVENT.size or any(w > MAX_BITS for w in fixed) or
                (mode == SINGLE and len(set(fixed)) != 1) or (mode == ADAPTIVE and any(fixed))):
            raise ValueError("invalid packed header")
        result = []
        remaining = particles
        for _ in range(events):
            start = time.perf_counter() if event_seconds is not None else 0
            tag, count = reader.fields(EVENT)
            if count > remaining or count > MAX_FILE // F64.size:
                raise ValueError("invalid particle count")
            remaining -= count
            if tag in (RAW, FLOAT32):
                layout = F64 if tag == RAW else F32
                result.append(decode_float(reader.take(count * layout.size), layout))
            elif tag == PACKED:
                if mode == ADAPTIVE:
                    widths = unpack(reader.take((18 * count + 7) // 8), [6] * (3 * count))
                else:
                    widths = fixed * count
                if any(w > MAX_BITS for w in widths):
                    raise ValueError("unsupported width")
                result.append(decoded_payload(reader.take((sum(widths) + 7) // 8), widths, domains))
            else:
                raise ValueError("unknown event tag")
            if event_seconds is not None:
                event_seconds.append(time.perf_counter() - start)
        result = tuple(result)
    else:
        raise ValueError("unknown format magic")
    if reader.pos != len(body) or sum(map(len, result)) != particles:
        raise ValueError("file counts or length do not match records")
    return result
