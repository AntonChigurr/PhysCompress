from fractions import Fraction as F
from itertools import product
import math
from types import SimpleNamespace

import numpy as np
import pytest

from physcompress import discrete
from physcompress.audit_a import EventTrial, METHODS, serialize
from physcompress.codec import HEADER, EVENT, Domains, MAX_BITS, decode_file as v1_decode, packed_payload, seal, transformed, zstd_wrap
from physcompress.codec_a import AXIS, GLOBAL, INDIVIDUAL, OFFSETS, Record, adaptive_record, decode_file, encode_v2
from physcompress.discrete import Bounded, bounded_allocate, incompatible_rows, joint_round, particle_states, rational_compatible
from physcompress.encode import encode_dataset
from physcompress.optimize import PairProblem
from physcompress.verify import Guarantees, verify_event

G = Guarantees(F(1,100))
D = Domains()
PAIR = ((1., 0., 0.), (2., 1., 0.))


def test_bounded_allocation_edges_and_active_lower_bound(monkeypatch):
    assert bounded_allocate((), G, D).widths == []
    single = bounded_allocate(PAIR[:1], G, D)
    assert single.status == "cap-optimal" and single.widths == [12, 12, 12]
    impossible = bounded_allocate(((1., 0., 0.), (1., 1e-12, 0.)), G, D)
    assert impossible.widths is None and "width-limit" in impossible.status
    monkeypatch.setattr(discrete, "MAX_BITS", 12)
    guarantee = Guarantees(F(2,100))
    limited = bounded_allocate(PAIR, guarantee, D)
    assert limited.widths == [12]*6
    lower = np.log(np.tile(D.scales, 2)) - 12 * math.log(2)
    assert np.all(limited.z >= lower)
    assert np.all(limited.z <= PairProblem(PAIR, guarantee).cap)
    assert PairProblem(PAIR, guarantee).values(limited.z).max() <= 0.


def test_states_conflicts_and_exhaustive_local_optimum():
    p = np.log(D.scales) - 12.5*math.log(2)
    states = [particle_states(p, G, D)]*2
    assert len(states[0]) == 8
    assert all(set(s) <= {12, 13} for s in states[0])
    conflicts = set(incompatible_rows(PAIR, states, G, D))
    assert conflicts and len(conflicts) < 64
    for a, b in product(range(8), repeat=2):
        exact = rational_compatible(PAIR[1], PAIR[0], states[1][a], states[0][b], G, D)
        assert exact is not None
        assert ((1, a, 0, b) in conflicts) == (not exact)
    bounded = Bounded(np.tile(p, 2), [13]*6, "fixture", 0.)
    joint = joint_round(PAIR, bounded, G, D)
    assert joint.incumbent == min(sum(s)+sum(t) for s in states[0] for t in states[1]
                                 if rational_compatible(*PAIR, s, t, G, D))
    assert joint.lower_bound == joint.incumbent and joint.gap == 0.
    assert (joint.states, joint.conflicts) == (16, len(conflicts))


def test_timeout_keeps_independent_candidate(monkeypatch):
    def timeout(*a, **k):
        assert k["options"]["time_limit"] == 5.
        return SimpleNamespace(x=None, status=1, message="Time limit reached",
                               mip_dual_bound=70, mip_gap=None)
    monkeypatch.setattr(discrete, "milp", timeout)
    ctx = EventTrial(PAIR, G, D, (18, 18, 18))
    record, details = ctx.choose("joint-v1")
    assert "Time limit" in details["milp_status"] and details["milp_lower_bound"] == 70
    assert not details["fallback"] and details["candidate"] == 1
    blob, _ = serialize("joint-v1", [record], D, ctx.global_widths)
    assert verify_event(PAIR, decode_file(blob)[0], G).accepted


@pytest.mark.parametrize("method", METHODS)
def test_factorial_roundtrip_and_accounting(method):
    dup = ((1., .1, .1), (2., .1, .1))
    context = [EventTrial(ev, G, D, (19, 16, 18)) for ev in ((), PAIR, dup)]
    records = [c.choose(method)[0] for c in context]
    blob, size = serialize(method, records, D, (19, 16, 18))
    assert size.total == len(blob) == size.header + size.bit_width_metadata + size.event_metadata + size.lossless_fallback + size.payload
    actual = decode_file(zstd_wrap(blob))
    assert actual[0] == () and actual[2] == dup
    assert verify_event(PAIR, actual[1], G).accepted
    if method.endswith("-v1"):
        assert v1_decode(blob) == actual


@pytest.mark.parametrize("tag,metadata", [(GLOBAL, b""), (AXIS, bytes.fromhex("410410")),
                                         (INDIVIDUAL, bytes.fromhex("4104104100"))])
def test_reject_bad_v2_metadata(tag, metadata):
    blob, _ = encode_v2([Record(tag, 2, metadata, b"")], D, (16, 16, 16))
    with pytest.raises(ValueError):
        decode_file(blob)
    with pytest.raises(ValueError):
        decode_file(blob[:-1])
    bad = bytearray(blob[:-4])
    bad[HEADER.size] = 255
    with pytest.raises(ValueError, match="tag"):
        decode_file(seal(bytes(bad)))


def test_compact_offsets_and_v1_compatibility():
    widths = [14,15,16]*16 + [15,16,17]*16
    event = tuple((1., (k%10)/10, k/100) for k in range(32))
    blob = packed_payload(transformed(event), widths, D)
    record = adaptive_record(widths, blob, len(event))
    assert record.tag == OFFSETS and len(record.metadata) == 5+12
    container, _ = encode_v2([record], D, (14,14,14))
    assert verify_event(event, decode_file(container)[0], G).accepted
    bad = bytearray(container[:-4])
    bad[HEADER.size+EVENT.size+3] |= 0xe0
    with pytest.raises(ValueError, match="offset"):
        decode_file(seal(bytes(bad)))
    for method in ("raw", "phys", "axis+zstd"):
        old, _, _ = encode_dataset([PAIR], G, D, method)
        assert decode_file(old) == v1_decode(old)


@pytest.mark.parametrize("profile", [(16,16,16), (16,17,18)])
def test_global_fixed_and_axis_profiles(profile):
    payload = packed_payload(transformed(PAIR), profile*2, D)
    blob, size = encode_v2([Record(GLOBAL, 2, b"", payload)], D, profile)
    assert size.bit_width_metadata == 3
    assert verify_event(PAIR, decode_file(blob)[0], G).accepted
