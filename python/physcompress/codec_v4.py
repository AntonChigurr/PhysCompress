"""PHYC v4 framing, independent decoding and accounting from bytes."""
from collections import Counter
from fractions import Fraction
import math
import struct
import zlib

import zstandard as zstd

from . import codec as c, codec_e2 as geo
from .verify_massive import canonical

VERSION = 4
FRAME = struct.Struct("<IBBI")
WORD = struct.Struct("<d")
MAX_EVENTS = 100_000
MAX_PARTICLES = 1_000_000
MAX_PACKED = 4096
SECTIONS = ("header", "event_metadata", "identity", "mass_metadata", "mass_payload",
            "tree", "mapping", "scales", "widths", "energy", "angles", "escape",
            "fallback", "padding", "raw_coordinates", "float32")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pack_lsb(values, width):
    data = bytearray()
    value = bits = 0
    for item in values:
        value |= item << bits
        bits += width
        while bits >= 8:
            data.append(value & 255)
            value >>= 8
            bits -= 8
    if bits:
        data.append(value)
    return bytes(data)


def indices(reader, n, width):
    data = reader.take((n*width+7)//8)
    values = []
    hold = bits = pos = 0
    for _ in range(n):
        while bits < width:
            hold |= data[pos] << bits
            pos += 1
            bits += 8
        values.append(hold & ((1 << width)-1))
        hold >>= width
        bits -= width
    require(not hold, "nonzero mass padding")
    return values


def mass_class(m):
    return 0 if not any(m) else 1 if all(m) else 2


def mass_block(m):
    """Input is canonical. Length ties use the lower tag."""
    if not any(m):
        return 0, b""
    dense = b"".join(map(WORD.pack, m))
    choices = [(1, dense)]
    if not all(m):
        choices.append((2, pack_lsb((int(x > 0) for x in m), 1) +
                        b"".join(WORD.pack(x) for x in m if x)))
    table = sorted(set(m))
    if len(table) == 1:
        choices.append((3, WORD.pack(table[0])))
    elif len(table) < len(m):
        lookup = {x: i for i, x in enumerate(table)}
        choices.append((4, c.COUNT.pack(len(table)) + b"".join(map(WORD.pack, table)) +
                        pack_lsb(map(lookup.get, m), (len(table)-1).bit_length())))
    return min(choices, key=lambda x: (len(x[1]), x[0]))


def read_mass(data, n, cls, tag):
    r = c.Reader(data)
    payload = 0

    def word():
        nonlocal payload
        payload += 8
        x, = r.fields(WORD)
        require(math.isfinite(x) and math.copysign(1, x) > 0, "invalid mass word")
        return x

    if tag == 0:
        m = [0.] * n
    elif tag == 1:
        m = [word() for _ in range(n)]
    elif tag == 2:
        bits = indices(r, n, 1)
        m = [word() if b else 0. for b in bits]
        require(sum(bits) == sum(x > 0 for x in m), "bitmap flagged zero")
    elif tag == 3:
        m = [word()] * n
        require(cls == 1, "invalid common mass")
    elif tag == 4:
        d, = r.fields(c.COUNT)
        require(1 <= d <= n and 8*d <= len(data)-4, "dictionary length")
        table = [word() for _ in range(d)]
        require(all(a < b for a, b in zip(table, table[1:])), "dictionary order")
        ids = indices(r, n, (d-1).bit_length())
        require(set(ids) == set(range(d)), "invalid dictionary references")
        m = [table[i] for i in ids]
    else:
        raise ValueError("unknown mass encoding")
    require(r.pos == len(data) and mass_class(m) == cls and (cls == 0) == (tag == 0),
            "invalid mass class or length")
    return m, payload


def frame(geometry, masses):
    tag, data = mass_block(masses)
    return FRAME.pack(6+len(geometry)+len(data), mass_class(masses), tag, len(geometry)) + geometry + data


def assemble(records, count):
    dom = c.Domains()
    header = c.HEADER.pack(c.MAGIC, VERSION, 0, len(records), count, *dom.centers, *dom.scales, 0, 0, 0)
    data = c.seal(header + b"".join(records))
    require(len(data) <= c.MAX_FILE, "file too large")
    return data


def order(parents):
    """Linear parent walk, rejecting cycles before field reconstruction."""
    seen = {0}
    result = [0]
    for start in range(1, len(parents)):
        chain, active = [], set()
        i = start
        while i not in seen:
            require(i < len(parents) and i not in active, "invalid tree topology")
            active.add(i)
            chain.append(i)
            i = parents[i]
        result.extend(reversed(chain))
        seen.update(active)
    return result


def geometry(r, size, remaining, dom=geo.DEFAULT):
    origin = r.pos
    kind, n = r.fields(c.EVENT)
    require(n <= remaining, "particle count exceeds declared total")
    size["event_metadata"] += 5
    if kind == geo.RAW:
        size["fallback"] = 24*n
        return tuple(c.F64.iter_unpack(r.take(24*n))), None, kind
    require(kind in (1, 2) and 0 < n <= MAX_PACKED, "unsupported geometry or count")
    flags, = r.take(1)
    size["event_metadata"] += 1
    require(flags < 16 and (not flags & 12 or flags & 1), "invalid flags")
    m, groups = n, range(n)
    if flags & 2:
        m, = r.fields(c.COUNT)
        require(0 < m < n, "invalid vertex count")
        w = (m-1).bit_length()
        groups = c.unpack(r.take((n*w+7)//8), [w]*n)
        require(set(groups) == set(range(m)), "invalid mapping")
        size["mapping"] = r.pos-origin-6
    if kind == geo.TREE:
        w = (m-1).bit_length()
        size["tree"] = ((m-1)*w+7)//8
        parents = [-1]+c.unpack(r.take(size["tree"]), [w]*(m-1))
        traversal = order(parents)
    exact, columns = [], []
    for axis, length in enumerate((n, m, m)):
        start = r.pos
        widths = geo._widths_decode(r, length)
        size["widths"] += r.pos-start
        quant = [v for v in widths if v != geo.ESC]
        local = axis != 0 and flags & 1
        shared = axis != 0 and flags & (2 << axis)
        require(not shared or len(quant) >= 2, "invalid shared exponent")
        k = (1 if shared else len(quant)) if local else 0
        exps = struct.unpack(f"<{k}b", r.take(k))
        size["scales"] += k
        nb = (sum(quant)+7)//8
        size["angles" if axis else "energy"] += nb
        codes = iter(c.unpack(r.take(nb), quant))
        values, literals = [None]*length, {}
        t = 0
        for i, w in enumerate(widths):
            if w == geo.ESC:
                value, = r.fields(WORD)
                require(math.isfinite(value), "nonfinite escape")
                literals[i] = value
                values[i] = Fraction(value)
                size["escape"] += 8
            else:
                exponent = exps[0 if shared else t] if local else geo.GLOBAL
                values[i] = geo.midpoint(next(codes), Fraction(dom.centers[axis]) if exponent == geo.GLOBAL else 0,
                                         geo.scale(axis, exponent, dom), w)
                t += 1
        if axis and kind == geo.TREE:
            for v in traversal[1:]:
                if v not in literals:
                    values[v] += values[parents[v]]
        column = []
        for i, v in enumerate(groups if axis else range(n)):
            if v in literals:
                exact.append((i, axis))
                column.append(literals[v])
            else:
                column.append(float(values[v]) if axis else math.exp(float(values[v])))
        columns.append(column)
    return tuple(zip(*columns)), tuple(exact), kind


def decode_frame(body, remaining=MAX_PARTICLES):
    r = c.Reader(body)
    length, cls, tag, g = r.fields(FRAME)
    require(length == len(body)-4 and 5 <= g <= length-6, "event framing")
    size = Counter(event_metadata=8)
    try:
        sub = c.Reader(r.take(g))
        triples, escapes, kind = geometry(sub, size, remaining)
        require(sub.pos == g, "trailing geometry")
    except OverflowError as exc:
        raise ValueError("geometry overflow") from exc
    block = r.take(length-6-g)
    masses, payload = read_mass(block, len(triples), cls, tag)
    size.update(mass_metadata=2+len(block)-payload, mass_payload=payload)
    require(sum(size.values()) == len(body), "event accounting mismatch")
    event = canonical([(*p, mu) for p, mu in zip(triples, masses, strict=True)])
    return event, size, escapes, kind, tag

def unwrap(blob):
    require(len(blob) <= c.MAX_FILE, "file size limit")
    if not blob.startswith(c.ZSTD_MAGIC):
        return blob
    try:
        params = zstd.get_frame_parameters(blob)
        require(0 < params.content_size <= c.MAX_FILE and params.window_size <= c.MAX_FILE,
                "invalid Zstandard limits")
        data = zstd.ZstdDecompressor().decompress(blob, allow_extra_data=False)
        require(not data.startswith(c.ZSTD_MAGIC), "nested wrapper")
        if data.startswith(c.MAGIC+b"\x04"):
            require(params.has_checksum, "missing Zstandard checksum")
        return data
    except zstd.ZstdError as exc:
        raise ValueError("bad Zstandard frame") from exc


def decode(blob):
    data = unwrap(blob)
    require(len(data) >= 25 and zlib.crc32(data[:-4]) == c.CRC.unpack(data[-4:])[0], "CRC or size")
    r = c.Reader(memoryview(data)[:-4])
    if data.startswith(c.RAW_MAGIC):
        _, version, count, remaining = r.fields(c.RAW_HEADER)
    else:
        magic, version, mode, count, remaining, *params = r.fields(c.HEADER)
        require(magic == c.MAGIC and version in (1, 2, 3, 4), "unknown format")
    require(count <= MAX_EVENTS and remaining <= MAX_PARTICLES, "declared size limit")
    if version < 3 or data.startswith(c.RAW_MAGIC):
        events = tuple(canonical([(*p, 0.) for p in event]) for event in geo.decode_file(data))
        return events, [()] * len(events), [], version
    require(not mode and not any(params[6:]), "reserved fields")
    dom = c.Domains(tuple(params[:3]), tuple(params[3:6]))
    require(version == 3 or dom == geo.DEFAULT, "unsupported v4 domains")
    events, masks, records = [], [], []
    for _ in range(count):
        if version == 3:
            try:
                triples, mask, kind = geometry(r, Counter(), remaining, dom)
            except OverflowError as exc:
                raise ValueError("coordinate overflow") from exc
            event = canonical([(*p, 0.) for p in triples])
        else:
            length, = r.fields(c.COUNT)
            r.pos -= 4
            event, size, mask, kind, tag = decode_frame(r.take(length+4), remaining)
            records.append(dict(n=len(event), kind=kind, mass_tag=tag, sections=dict(size)))
        remaining -= len(event)
        events.append(event)
        masks.append(mask)
    require(remaining == 0 and r.pos == len(data)-4, "stream length or count mismatch")
    return tuple(events), masks, records, version


def decode_file(blob):
    return decode(blob)[0]


def accounting(records):
    total = Counter(dict.fromkeys(SECTIONS, 0))
    total["header"] = c.HEADER.size+c.CRC.size
    for row in records:
        total.update(row["sections"])
    return dict(total)
