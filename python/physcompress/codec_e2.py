"""Version 3 geometric serialization and standalone decoder."""
from dataclasses import dataclass
from fractions import Fraction
import math
import struct
import zlib

import zstandard as zstd

from .codec import (
    CRC, EVENT, F64, HEADER, MAGIC, MAX_BITS, MAX_FILE, ZSTD_MAGIC,
    Domains, Reader, decode_float, float_payload, pack, seal, unpack,
)
from .codec_a import decode_file as decode_older
from .geometry import root_paths
from .verify import canonical_event

VERSION = 3
RAW, SCALAR, TREE = range(3)
ESC = 63
GLOBAL = -128
COUNT = struct.Struct("<I")
REAL = struct.Struct("<d")
DEFAULT = Domains()


@dataclass
class Accounting:
    header: int = 0
    events: int = 0
    tree: int = 0
    shared: int = 0
    scales: int = 0
    widths: int = 0
    packed: int = 0
    escape: int = 0
    raw: int = 0

    @property
    def total(self):
        return sum(vars(self).values())

    def add(self, other):
        for key, value in vars(other).items():
            setattr(self, key, getattr(self, key) + value)


@dataclass(frozen=True)
class Record:
    data: bytes
    size: Accounting
    count: int
    kind: int


def _bytes(widths):
    return (sum(widths)+7)//8


def _widths_encode(widths):
    if not widths:
        return b""
    unique = set(widths) - {ESC}
    if not unique:
        return bytes([ESC])
    if len(unique) == 1:
        w, = unique
        if ESC not in widths:
            return bytes([w])
        bitmap = pack([int(k == ESC) for k in widths], [1]*len(widths))
        if len(bitmap) <= (6*len(widths)+7)//8:
            return bytes([128+w]) + bitmap
    return b"\xff" + pack(widths, [6]*len(widths))


def _widths_decode(reader, n):
    if n == 0:
        return []
    t, = reader.take(1)
    if t <= MAX_BITS or t == ESC:
        return [t]*n
    if 128 <= t <= 128+MAX_BITS:
        return [ESC if b else t-128 for b in unpack(reader.take((n+7)//8), [1]*n)]
    if t != 255:
        raise ValueError("invalid geometric width tag")
    widths = unpack(reader.take((6*n+7)//8), [6]*n)
    if any(w > MAX_BITS and w != ESC for w in widths):
        raise ValueError("invalid geometric width")
    return widths


def scale(axis, e, domains=DEFAULT):
    return Fraction(domains.scales[axis]) if e == GLOBAL else Fraction(2)**e


def code(value, center, s, width):
    x = value - center
    if abs(x) > s:
        raise ValueError("outside quantizer")
    return min((1<<width)-1, ((x+s)*(1<<width)) // (2*s))


def midpoint(k, center, s, w):
    return center+s*(Fraction(2*k+1, 1<<w)-1)


def _field(axis, widths, values, escapes, exponents, local, domains, shared_scale=False):
    width_data = _widths_encode(widths)
    exps, codes, code_widths = [], [], []
    lossless = bytearray()
    for w, v, original, e in zip(widths, values, escapes, exponents, strict=True):
        if w == ESC:
            lossless.extend(REAL.pack(original))
            continue
        if local:
            exps.append(e)
        center = Fraction(domains.centers[axis]) if e == GLOBAL else Fraction(0)
        codes.append(code(v, center, scale(axis,e,domains), w))
        code_widths.append(w)
    if shared_scale:
        exps = exps[:1]
    scales = struct.pack(f"<{len(exps)}b", *exps)
    packed = pack(codes, code_widths)
    return width_data+scales+packed+lossless, (len(width_data),len(scales),len(packed),len(lossless))


def _field_read(reader, n, axis, local, domains, shared_scale=False):
    widths = _widths_decode(reader, n)
    quant = [w for w in widths if w != ESC]
    if shared_scale:
        if not local or len(quant) < 2:
            raise ValueError("invalid shared scale metadata")
        exponent, = reader.fields(struct.Struct("<b"))
        exponents = iter([exponent] * len(quant))
    else:
        exponents = iter(struct.unpack(f"<{len(quant)}b",reader.take(len(quant)))) if local else iter([GLOBAL]*len(quant))
    values = iter(unpack(reader.take(_bytes(quant)),quant))
    out = []
    for w in widths:
        if w == ESC:
            value, = reader.fields(REAL)
            if not math.isfinite(value):
                raise ValueError("nonfinite escape")
            out.append((Fraction(value),True))
        else:
            e = next(exponents)
            center = Fraction(domains.centers[axis]) if e == GLOBAL else Fraction(0)
            out.append((midpoint(next(values),center,scale(axis,e,domains),w),False))
    return out


def raw_record(event):
    data = float_payload(event,F64)
    return Record(EVENT.pack(RAW,len(event))+data,Accounting(events=EVENT.size,raw=len(data)),len(event),RAW)


def record(event, vertices, groups, parents, residuals, exponents, widths, local, domains=DEFAULT,
           compact=False):
    n, m = len(event), len(vertices)
    kind = SCALAR if parents is None else TREE
    shared = m != n
    out = bytearray(EVENT.pack(kind,n))
    common = [False, False, False]
    if compact and local:
        for axis in (1, 2):
            active = [e for e, w in zip(exponents[axis], widths[axis], strict=True) if w != ESC]
            common[axis] = len(active) >= 2 and len(set(active)) == 1
    out.append(int(local)+2*shared+4*common[1]+8*common[2])
    size = Accounting(events=EVENT.size+1)
    if shared:
        mapping = COUNT.pack(m) + pack(groups, [max(0,(m-1).bit_length())]*n)
        out.extend(mapping)
        size.shared = len(mapping)
    if parents is not None and m:
        data = pack(parents[1:],[max(0,(m-1).bit_length())]*(m-1))
        out.extend(data)
        size.tree += len(data)
    fields = (
        (tuple(Fraction(math.log(q)) for q,_,_ in event),tuple(q for q,_,_ in event)),
        (tuple(v[0] for v in residuals),tuple(v[0] for v in vertices)),
        (tuple(v[1] for v in residuals),tuple(v[1] for v in vertices)),
    )
    for i,(values,lossless) in enumerate(fields):
        data, (wm,sc,p,esc) = _field(i,widths[i],values,lossless,exponents[i],i>0 and local,domains,common[i])
        out.extend(data)
        size.widths += wm
        size.scales += sc
        size.packed += p
        size.escape += esc
    if size.total != len(out):
        raise RuntimeError("geometric record accounting failed")
    return Record(bytes(out),size,n,kind)


def encode_file(records, domains=DEFAULT):
    records = tuple(records)
    size = Accounting(header=HEADER.size+CRC.size)
    buffer = bytearray(HEADER.pack(MAGIC,VERSION,0,len(records),sum(x.count for x in records),
                                   *domains.centers,*domains.scales,0,0,0))
    for row in records:
        buffer.extend(row.data)
        size.add(row.size)
    blob = seal(bytes(buffer))
    if size.total != len(blob):
        raise RuntimeError("geometric file accounting failed")
    return blob,size


def _angular_values(field, parents):
    if parents is None:
        return [float(x) for x,_ in field]
    paths = root_paths(parents)
    out = [Fraction(0)]*len(field)
    for i in sorted(range(len(field)),key=lambda j: len(paths[j])):
        value, escaped = field[i]
        out[i] = value if escaped or i == 0 else out[parents[i]] + value
    return list(map(float,out))


def read_record(reader, domains):
    kind,n = reader.fields(EVENT)
    if n > MAX_FILE//F64.size:
        raise ValueError("invalid particle count")
    if kind == RAW:
        return decode_float(reader.take(n*F64.size),F64)
    if kind not in (SCALAR,TREE):
        raise ValueError("invalid geometric record type")
    flags, = reader.take(1)
    if flags & ~15 or flags & 12 and not flags & 1:
        raise ValueError("invalid geometric flags")
    local = bool(flags&1)
    m, groups = n, range(n)
    if flags&2:
        m, = reader.fields(COUNT)
        if not 0 < m < n:
            raise ValueError("invalid shared count")
        sizes = [(m-1).bit_length()]*n
        groups = unpack(reader.take(_bytes(sizes)),sizes)
        if set(groups) != set(range(m)):
            raise ValueError("invalid shared map")
    parents = None
    if kind == TREE:
        sizes = [max(0,(m-1).bit_length())]*max(0,m-1)
        parents = (-1,*unpack(reader.take(_bytes(sizes)),sizes)) if m else ()
        root_paths(parents)
    energy = _field_read(reader,n,0,False,domains)
    x = _angular_values(_field_read(reader,m,1,local,domains,bool(flags&4)),parents)
    y = _angular_values(_field_read(reader,m,2,local,domains,bool(flags&8)),parents)
    return canonical_event([(float(q) if escaped else math.exp(float(q)),x[g],y[g])
                            for (q,escaped),g in zip(energy,groups,strict=True)])


def decode_record(data, domains=DEFAULT):
    reader = Reader(data)
    out = read_record(reader,domains)
    if reader.pos != len(data):
        raise ValueError("trailing event bytes")
    return out


def decode_file(data):
    if data.startswith(ZSTD_MAGIC):
        try:
            length = zstd.frame_content_size(data)
            if not 0 <= length <= MAX_FILE:
                raise ValueError("invalid Zstandard content size")
            data = zstd.ZstdDecompressor().decompress(data,allow_extra_data=False)
        except zstd.ZstdError as exc:
            raise ValueError("invalid Zstandard stream") from exc
    if not data.startswith(MAGIC+bytes([VERSION])):
        return decode_older(data)
    if not HEADER.size+CRC.size <= len(data) <= MAX_FILE:
        raise ValueError("invalid v3 length")
    body = memoryview(data)[:-CRC.size]
    if CRC.unpack_from(data,len(body))[0] != zlib.crc32(body):
        raise ValueError("checksum mismatch")
    reader = Reader(body)
    _,_,mode,events,count,*params = reader.fields(HEADER)
    if mode or any(params[6:]) or events > len(body)//EVENT.size:
        raise ValueError("invalid v3 header")
    domains = Domains(tuple(params[:3]),tuple(params[3:6]))
    try:
        out = tuple(read_record(reader,domains) for _ in range(events))
    except OverflowError as exc:
        raise ValueError("decoded coordinate overflow") from exc
    if reader.pos != len(body) or sum(map(len,out)) != count:
        raise ValueError("invalid v3 particle count or length")
    return out
