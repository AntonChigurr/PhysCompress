"""E1.0-A format v2. The public reader also accepts the unchanged v1."""
from dataclasses import dataclass
import zlib

import zstandard as zstd

from .codec import (
    CRC, EVENT, F64, FIXED, HEADER, MAGIC, MAX_BITS, MAX_FILE, SINGLE, ZSTD_MAGIC,
    Domains, Reader, Size, decode_file as decode_v1, decode_float, decoded_payload,
    pack, seal, unpack,
)

VERSION = 2
RAW, GLOBAL, AXIS, INDIVIDUAL, OFFSETS = range(5)
NAMES = ("raw", "global", "axis", "individual", "offsets")


@dataclass(frozen=True)
class Record:
    tag: int
    count: int
    metadata: bytes
    payload: bytes

    @property
    def bytes(self):
        return EVENT.size + len(self.metadata) + len(self.payload)


def adaptive_record(widths, payload, count):
    direct = Record(INDIVIDUAL, count, pack(widths, [6]*len(widths)), payload)
    bases = [min(widths[k::3], default=0) for k in range(3)]
    offsets = [w-bases[c % 3] for c, w in enumerate(widths)]
    sizes = [max(offsets[k::3], default=0).bit_length() for k in range(3)]
    metadata = pack(bases, [6]*3) + pack(sizes, [3]*3) + pack(offsets, sizes*count)
    compact = Record(OFFSETS, count, metadata, payload)
    return min((direct, compact), key=lambda r: (r.bytes, r.tag))


def encode_v2(records, domains, global_widths):
    records = tuple(records)
    uniform = len(set(global_widths)) == 1
    out = bytearray(HEADER.pack(MAGIC, VERSION, SINGLE if uniform else FIXED, len(records),
                                sum(r.count for r in records), *domains.centers, *domains.scales,
                                *global_widths))
    size = Size(header=HEADER.size+CRC.size-3, bit_width_metadata=3)
    for r in records:
        out.extend(EVENT.pack(r.tag, r.count))
        out.extend(r.metadata)
        out.extend(r.payload)
        size.event_metadata += EVENT.size
        size.bit_width_metadata += len(r.metadata)
        if r.tag == RAW:
            size.lossless_fallback += len(r.payload)
        else:
            size.payload += len(r.payload)
    blob = seal(bytes(out))
    if size.total != len(blob):
        raise RuntimeError("v2 byte accounting mismatch")
    return blob, size


def decode_file(data, event_seconds=None):
    import time

    if data.startswith(ZSTD_MAGIC):
        try:
            expected = zstd.frame_content_size(data)
            if expected < 0 or expected > MAX_FILE:
                raise ValueError("unsupported zstandard frame size")
            data = zstd.ZstdDecompressor().decompress(data, allow_extra_data=False)
        except zstd.ZstdError as exc:
            raise ValueError("invalid zstandard stream") from exc
    if not data.startswith(MAGIC + bytes([VERSION])):
        return decode_v1(data, event_seconds)
    if len(data) > MAX_FILE or len(data) < HEADER.size + CRC.size:
        raise ValueError("invalid v2 file length")
    body = memoryview(data)[:-CRC.size]
    if CRC.unpack_from(data, len(body))[0] != zlib.crc32(body):
        raise ValueError("checksum mismatch")
    reader = Reader(body)
    _, _, mode, events, remaining, *params = reader.fields(HEADER)
    domains = Domains(tuple(params[:3]), tuple(params[3:6]))
    global_widths = tuple(params[6:])
    if (mode not in (SINGLE, FIXED) or (mode == SINGLE and len(set(global_widths)) != 1) or
            any(w > MAX_BITS for w in global_widths) or events > len(body)//EVENT.size):
        raise ValueError("invalid v2 header")
    decoded = []
    for _ in range(events):
        start = time.perf_counter() if event_seconds is not None else 0
        tag, count = reader.fields(EVENT)
        if count > remaining or count > MAX_FILE//F64.size:
            raise ValueError("invalid particle count")
        remaining -= count
        if tag == RAW:
            event = decode_float(reader.take(count * F64.size), F64)
        else:
            if tag == GLOBAL:
                widths = global_widths * count
            elif tag == AXIS:
                profile = unpack(reader.take(3), [6]*3)
                if any(w > MAX_BITS for w in profile):
                    raise ValueError("unsupported event width")
                widths = profile * count
            elif tag == INDIVIDUAL:
                widths = unpack(reader.take((18*count+7)//8), [6]*(3*count))
            elif tag == OFFSETS:
                bases = unpack(reader.take(3), [6]*3)
                lengths = unpack(reader.take(2), [3]*3)
                if any(w > MAX_BITS for w in bases) or any(k > 6 for k in lengths):
                    raise ValueError("invalid base or offset width")
                offsets = unpack(reader.take((sum(lengths)*count+7)//8), lengths*count)
                widths = [bases[c%3]+d for c, d in enumerate(offsets)]
            else:
                raise ValueError("invalid v2 event tag")
            if any(w > MAX_BITS for w in widths):
                raise ValueError("unsupported resulting width")
            event = decoded_payload(reader.take((sum(widths)+7)//8), widths, domains)
        decoded.append(event)
        if event_seconds is not None:
            event_seconds.append(time.perf_counter()-start)
    if remaining or reader.pos != len(body):
        raise ValueError("v2 length or particle total mismatch")
    return tuple(decoded)
