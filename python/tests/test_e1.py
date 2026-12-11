from fractions import Fraction as F
from itertools import combinations, product
import math
from types import SimpleNamespace

import numpy as np
import pytest

from physcompress import optimize
from physcompress.codec import (
    ADAPTIVE, EVENT, F32, HEADER, MAX_BITS, Domains, decode_file, midpoint_code,
    midpoint_value, pack, raw_encode, seal, unpack, decoded_payload,
)
from physcompress.encode import METHODS, encode_dataset
from physcompress.optimize import PairProblem, convex_allocate
from physcompress.verify import Guarantees, canonical_event, verify_dataset, verify_event


DOMAIN = Domains()
G = Guarantees(F(1, 100))
EVENT0 = ((1.25, .1, -.3), (2.5, .7, .2), (.9, -.5, .8))


@pytest.mark.parametrize("width", [0, 1, 6, 16, 32])
def test_quantizer_endpoints(width):
    assert midpoint_code(-4., 0., 4., width) == 0
    assert midpoint_code(4., 0., 4., width) == (1 << width) - 1
    assert midpoint_code(midpoint_value(0, 0., 4., width), 0., 4., width) == 0
    assert abs(midpoint_value((1 << width) - 1, 0., 4., width) - 4.) == math.ldexp(4., -width)
    with pytest.raises(ValueError):
        midpoint_code(math.nextafter(4., math.inf), 0., 4., width)


def test_bitstream_known_byte_order_and_padding():
    widths = [3, 0, 5, 1, 9, 32]
    vals = [5, 0, 16, 1, 341, 4294967295]
    payload = pack(vals, widths)
    expected = ("10110000" + "1" + "101010101" + "1"*32 + "0"*6)
    assert payload == int(expected, 2).to_bytes(7, "big")
    assert unpack(payload, widths) == vals
    with pytest.raises(ValueError):
        unpack(payload[:-1] + bytes([payload[-1] | 1]), widths)
    with pytest.raises(ValueError):
        pack([1], [0])


def test_known_binary64_and_float32():
    event = ((1.0, .5, -.5),)
    restored = decode_file(raw_encode((event,))[0])
    assert restored == (event,)
    data, _, rows = encode_dataset((event,), G, DOMAIN, "float32")
    assert not rows[0]["fallback"]
    assert F32.pack(*restored[0][0]).hex() == "0000803f0000003f000000bf"
    assert decode_file(data) == restored


def test_known_packed_coordinate_codes():
    # Fields 01 11 00 are the midpoints -6, +3, -3 on the three domains.
    assert decoded_payload(bytes([0b01110000]), [2, 2, 2], DOMAIN) == ((math.exp(-6), 3., -3.),)


@pytest.mark.parametrize("method", METHODS)
def test_event_boundaries_count_fallback_and_verification(method):
    duplicate = ((1., 1., 1.), (2., 1., 1.))
    extreme = ((math.nextafter(0., 1.), -1., 0.), (1e308, 2., 0.))
    edges = ((), EVENT0[:1], EVENT0, duplicate, extreme)
    data, size, rows = encode_dataset(edges, G, DOMAIN, method)
    assert size.total == sum(vars(size).values())
    if not method.endswith("+zstd"):
        assert size.total == len(data)
    restored = decode_file(data)
    assert [len(x) for x in restored] == [0, 1, 3, 2, 2]
    assert all(v.accepted for v in verify_dataset(edges, restored, G))
    assert restored[-2:] == edges[-2:]
    if not method.startswith("raw"):
        assert rows[-1]["fallback"] and rows[-2]["fallback"]


@pytest.mark.parametrize("bad", [((0., 0., 0.),), ((-1., 0., 0.),),
                                      ((float("nan"), 0., 0.),), ((1., float("inf"), 0.),),
                                      ((True, 0., 0.),), ((1., 0.),), ((10**500, 0., 0.),)])
def test_invalid_input(bad):
    with pytest.raises(ValueError):
        canonical_event(bad)
    with pytest.raises(ValueError):
        encode_dataset((bad,), G, DOMAIN, "phys")


def test_corruption_truncation_and_invalid_metadata():
    blob, _, _ = encode_dataset((EVENT0,), G, DOMAIN, "phys")
    for cut in (0, 1, 8, len(blob) - 1):
        with pytest.raises(ValueError):
            decode_file(blob[:cut])
    bad = bytearray(blob)
    bad[-5] ^= 1
    with pytest.raises(ValueError, match="checksum"):
        decode_file(bytes(bad))
    for offset, value in ((4, 255), (5, 255), (HEADER.size - 1, MAX_BITS + 1), (HEADER.size, 255)):
        bad = bytearray(blob[:-4])
        bad[offset] = value
        with pytest.raises(ValueError):
            decode_file(seal(bytes(bad)))
    bad = bytearray(blob[:-4])
    assert bad[5] == ADAPTIVE and bad[HEADER.size] == 1
    bad[HEADER.size + EVENT.size] |= 0xfc
    with pytest.raises(ValueError, match="width"):
        decode_file(seal(bytes(bad)))
    wrapped, _, _ = encode_dataset((EVENT0,), G, DOMAIN, "phys+zstd")
    with pytest.raises(ValueError):
        decode_file(wrapped + b"suffix")


def test_zero_pair_and_deliberately_wrong_reconstruction():
    before = ((1., 0., 0.), (2., 0., 0.))
    after = ((1., 0., 0.), (2., 1/10000, 0.))
    verdict = verify_event(before, after, G)
    assert verdict.zero_pair_violations == verdict.pair_violations == 1
    assert verdict.coordinate_violations == 0
    assert not verdict.accepted
    verdict = verify_event(EVENT0, EVENT0[::-1], G)
    assert not verdict.accepted
    with pytest.raises(ValueError, match="particle count"):
        verify_event(EVENT0, EVENT0[:-1], G)
    assert not verify_event(((1., 0., 0.),), ((math.nextafter(1.01, math.inf), 0., 0.),), G).accepted


def test_almost_collinear_and_explicit_optimizer_failure(monkeypatch):
    near = ((1., 0., 0.), (1., 1e-10, 1e-10))
    data, _, meta = encode_dataset((near,), Guarantees(F(1, 10000)), DOMAIN, "phys")
    assert decode_file(data) == (near,)
    assert meta[0]["fallback"]
    def failed(*args, **kwargs):
        return SimpleNamespace(success=False, nit=1, status=9, message="forced failure", x=np.array(args[1]))
    monkeypatch.setattr(optimize, "minimize", failed)
    data, _, meta = encode_dataset((EVENT0,), Guarantees(F(1, 1000)), DOMAIN, "phys")
    assert decode_file(data) == (EVENT0,)
    assert meta[0]["fallback"] and "forced failure" in meta[0]["reason"]


def test_independent_precision_retry(monkeypatch):
    # Force coarse first widths but let the actual candidate decoder and verifier decide.
    from physcompress import encode
    monkeypatch.setattr(encode, "convex_allocate",
                        lambda *a, **k: optimize.Allocation([10]*9, "test", 0.))
    data, _, rows = encode_dataset((EVENT0,), G, DOMAIN, "phys")
    assert not rows[0]["fallback"]
    assert rows[0]["retry"] > 0
    assert verify_event(EVENT0, decode_file(data)[0], G).accepted


def test_gradient_and_screening():
    problem = PairProblem(EVENT0, G)
    z = problem.cap - .5
    step = 2e-6
    numerical = np.column_stack([(problem.values(z + step * x) - problem.values(z - step * x)) / (2*step)
                                 for x in np.eye(len(z))])
    np.testing.assert_allclose(problem.jacobian(z), numerical, rtol=1e-6, atol=1e-9)
    for guarantee in (G, Guarantees(F(1, 20))):
        a = convex_allocate(EVENT0, guarantee, DOMAIN)
        b = convex_allocate(EVENT0, guarantee, DOMAIN, screen=False)
        assert a.widths == b.widths and a.widths is not None
        assert a.maximum_residual <= 0 and b.maximum_residual <= 0
        assert abs(a.objective - b.objective) < 1e-6
    assert a.screened == len(problem.rows)


def subset_square(event, subset):
    vectors = []
    for i in subset:
        q, x, y = map(F.from_float, event[i])
        h = x*x+y*y
        vectors.append((q*(1+h)/2, q*x, q*y, q*(1-h)/2))
    e, x, y, z = (sum(v[j] for v in vectors) for j in range(4))
    return e*e-x*x-y*y-z*z


def test_all_subsets_from_direct_four_vector_sums():
    blob, _, rows = encode_dataset((EVENT0,), G, DOMAIN, "phys")
    other, = decode_file(blob)
    assert other != EVENT0 and not rows[0]["fallback"]
    for r in range(len(EVENT0)+1):
        for subset in combinations(range(len(EVENT0)), r):
            reference = subset_square(EVENT0, subset)
            assert abs(subset_square(other, subset) - reference) <= G.epsilon * reference


def test_bounded_exhaustive_integer_optimum():
    # Rational enclosure on an analytic two-particle box, independent of SLSQP.
    event = ((1., 0., 0.), (1., 1., 0.))
    allocation = convex_allocate(event, G, DOMAIN)
    assert allocation.widths is not None
    def exp_at_most(x, rhs):
        term = total = F(1)
        for n in range(1, 9):
            term *= x/n
            total += term
        tail = (term*x/9) / (1-x/10)
        if total > rhs:
            return False
        assert total + tail <= rhs  # All comparisons must be decided by the enclosure.
        return True

    feasible = []
    for widths in product(range(12, 16), repeat=6):
        r, a, b, s, c, d = (F(scale, 2**width) for scale, width in
                             zip((24, 4, 4)*2, widths, strict=True))
        if max(a, b, c, d) > G.x_cap or not exp_at_most(max(r, s), G.energy_factor):
            continue
        if exp_at_most(r+s, (1+G.epsilon) / ((1+a+c)**2+(b+d)**2)):
            feasible.append(widths)
    assert all(12 <= width <= 15 for width in allocation.widths)
    assert tuple(allocation.widths) in feasible
    exact_integer_min = min(map(sum, feasible))
    assert exact_integer_min == 74
    assert allocation.model_bits <= exact_integer_min + 1e-6
    assert exact_integer_min <= sum(allocation.widths) < exact_integer_min + 6
