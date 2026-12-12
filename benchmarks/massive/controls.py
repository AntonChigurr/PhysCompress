"""Benchmark-only four-word raw and float32-triples control containers."""
import struct
import zlib
from physcompress import codec as c
from physcompress.codec_v4 import require, unwrap
from physcompress.verify_massive import canonical, verify

HEAD = struct.Struct("<4sIQ")
RAW = struct.Struct("<dddd")
SMALL = struct.Struct("<fffd")


def encode(events, g, small):
    out = bytearray(HEAD.pack(b"SM32" if small else b"SM64", len(events),sum(map(len,events))))
    reasons = []
    for event in events:
        reason = ""
        layout = RAW
        if small:
            try:
                payload = b"".join(SMALL.pack(*p) for p in event)
                if verify([event],[tuple(SMALL.iter_unpack(payload))],g).accepted:
                    layout = SMALL
                else:
                    reason = "float32 precision"
            except (ValueError, OverflowError):
                reason = "float32 range"
            out.append(int(layout == SMALL))
        reasons.append(reason)
        out.extend(c.COUNT.pack(len(event)))
        out.extend(b"".join(layout.pack(*p) for p in event))
    return c.seal(bytes(out)), reasons


def decode(blob):
    data = unwrap(blob)
    require(zlib.crc32(data[:-4]) == c.CRC.unpack(data[-4:])[0], "control CRC")
    r = c.Reader(data[:-4])
    magic,count,left = r.fields(HEAD)
    require(magic in (b"SM32",b"SM64"), "control version")
    small = magic == b"SM32"
    events, records, masks = [], [], []
    for _ in range(count):
        tag = r.take(1)[0] if small else 0
        n, = r.fields(c.COUNT)
        require(tag in (0,1) and n <= left, "invalid control")
        layout = SMALL if tag else RAW
        events.append(canonical(tuple(layout.iter_unpack(r.take(layout.size*n)))))
        section = "float32" if tag else "fallback" if small else "raw_coordinates"
        sections = dict(event_metadata=4+int(small),mass_payload=8*n)
        sections[section] = n*(layout.size-8)
        records.append(dict(sections=sections,kind=section,mass_tag="dense"))
        masks.append(() if tag else None)
        left -= n
    require(not left and r.pos == len(data)-4,"control counts")
    return tuple(events), masks, records, 0
