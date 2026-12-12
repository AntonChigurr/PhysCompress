from fractions import Fraction

import pytest

from physcompress.codec import EVENT as EVENT_HEADER, HEADER, seal, zstd_wrap
from physcompress.codec_e2 import ESC, RAW, SCALAR, TREE, decode_file, decode_record, encode_file, raw_record
from physcompress.e2 import Context
from physcompress.e21 import SCALAR as SCALAR_METHODS, encode, shortest
from physcompress.verify import Guarantees, verify_dataset

G = Guarantees(Fraction(1, 100))
EVENT = ((1., .26, .27), (2., .27, .27), (3., .26, .27), (4., .26 + 2**-40, .27))


def test_mixed_modes_and_deterministic_policy():
    records = [raw_record(EVENT)]
    for tree in (False, True):
        ctx = Context(EVENT, G, local=True, shared=True, tree=tree, compact=True)
        records.append(ctx.encode(ctx.fields(((ESC,)*4, (ESC,)*3, (ESC,)*3))))
    assert [r.kind for r in records] == [RAW, SCALAR, TREE]
    data, size = encode_file(records)
    assert size.total == len(data)
    assert decode_file(zstd_wrap(data)) == (EVENT,)*3
    events = ((), EVENT, EVENT[1:])
    a = encode(events, G)
    assert a == encode(events, G)
    assert all(z.accepted for z in verify_dataset(events, decode_file(a[0]), G))


def test_equal_byte_candidates_tie():
    raw = raw_record(EVENT)
    candidates = dict.fromkeys((*SCALAR_METHODS, "raw"), raw)
    assert shortest(candidates, tuple(reversed(SCALAR_METHODS))) == "scalar-global"


def test_compact_shared_exponents_and_invalid_flags():
    event = tuple((1., x, .27) for x in (.26, .27, .28, .29))
    regular = Context(event, G, local=True, shared=False, tree=False)
    compact = Context(event, G, local=True, shared=False, tree=False, compact=True)
    widths = next(regular.uniform_plans())
    a, b = regular.encode(widths), compact.encode(widths)
    assert decode_record(a.data) == decode_record(b.data)
    assert a.size.scales - b.size.scales == 6
    assert a.size.total - b.size.total == 6
    blob, _ = encode_file([b])
    body = bytearray(blob[:-4])
    body[HEADER.size+EVENT_HEADER.size] &= ~1
    with pytest.raises(ValueError, match="flags"):
        decode_file(seal(body))

    single = Context(event[:1], G, local=True, shared=False, tree=False, compact=True)
    blob, _ = encode_file([single.encode(next(single.uniform_plans()))])
    body = bytearray(blob[:-4])
    body[HEADER.size+EVENT_HEADER.size] |= 4
    with pytest.raises(ValueError, match="shared scale metadata"):
        decode_file(seal(body))


def test_branch_escape_resets_absolute_coordinate():
    event = ((1., .26, .27), (2., .27, .27), (3., .28, .27))
    c = Context(event, G, local=True, shared=True, tree=True, compact=True)
    assert c.parents == (-1, 0, 1)
    widths = ((ESC,)*3, (0, ESC, 0), (ESC,)*3)
    row = c.encode(widths)
    got = decode_record(row.data)
    assert got[0][1] == 0
    assert got[1][1] == event[1][1]
    assert got[2][1] == got[1][1]
    assert row.size.total == len(row.data)
    blob, _ = encode_file([row])
    body = bytearray(blob[:-4])
    body[HEADER.size+EVENT_HEADER.size+1] = 0b10010000  # 1 points to 2, 2 points to 1
    with pytest.raises(ValueError, match="cycle"):
        decode_file(seal(body))
