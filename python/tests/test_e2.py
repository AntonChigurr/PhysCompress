from fractions import Fraction
import math

import numpy as np
import pytest

from physcompress.codec import HEADER, seal, zstd_wrap
from physcompress.codec_e2 import ESC, TREE, _angular_values, decode_file
from physcompress.e2 import Context, METHODS, encode
from physcompress.geometry import TreeProblem, angular_residuals, mst, root_paths
from physcompress.verify import Guarantees, pair_mass, verify_dataset

G = Guarantees(Fraction(1, 100))
EVENT = ((1., .2, .3), (2., .2, .3), (3., .2 + 2**-40, .3),
         (4., .201, .301), (5., .2002, .3001))


def test_mst_order_and_exact_residuals():
    points = ((0., 0.), (1., 0.), (0., 1.), (1., 1.))
    assert mst(points) == (-1, 0, 0, 1)
    assert root_paths((-1, 2, 0)) == (frozenset(), {1, 2}, {2})
    residuals = angular_residuals(((2.**53, 0.), (1., 0.)), (-1, 0))
    assert residuals[0][0] + residuals[1][0] == 1
    field = [(Fraction(x), False) for x in (2**53, 1, -(2**53))]
    assert _angular_values(field, (-1, 0, 1)) == [2.**53, 2.**53, 1.]


@pytest.mark.parametrize("method", METHODS)
def test_independent_round_trip(method):
    original = ((), ((1., 0., 0.),), EVENT)
    blob, size, records, _ = encode(original, G, method)
    assert size.total == len(blob)
    assert size.total == HEADER.size + 4 + sum(row.size.total for row in records)
    got = decode_file(blob)
    assert decode_file(zstd_wrap(blob)) == got
    assert all(row.accepted for row in verify_dataset(original, got, G))
    assert pair_mass(*[tuple(map(Fraction, r)) for r in got[2][:2]]) == 0


def test_shared_tree_record_and_local_escape():
    event = ((1., 2.**140, .25), (2., .2, .3), (3., .2, .3),
             (math.ulp(0.), .20001, .3))
    ctx = Context(event, G, local=True, shared=True, tree=True)
    widths = tuple(tuple(ESC if forced else 22 for forced in axis) for axis in ctx.forced)
    row = ctx.encode(widths)
    from physcompress.codec_e2 import decode_record
    got = decode_record(row.data)
    assert row.kind == TREE and row.size.shared and row.size.scales and row.size.escape
    assert got[0][1] == event[0][1] and got[3][0] == event[3][0]
    assert got[1][1:] == got[2][1:]
    data, _, _, _ = encode((event,), G, "tree-convex")
    assert verify_dataset((event,), decode_file(data), G)[0].accepted


def test_caps_and_analytic_jacobian():
    event = ((1., .1, .2), (2., .11, .201), (3., .12, .2))
    ctx = Context(event, G, local=True, shared=True, tree=True)
    p = TreeProblem(event, ctx.vertices, ctx.groups, ctx.parents, [1.]*9, G)
    z = p.upper - .3
    assert p.values(z)[-1] > 0
    assert p.values(z)[-3] < 0
    h = np.eye(len(z))*1e-5
    numeric = np.column_stack([(p.values(z+j)-p.values(z-j))/2e-5 for j in h])
    np.testing.assert_allclose(p.jacobian(z), numeric, atol=1e-8)
    sol = p.solve("convex")
    assert sol.widths is not None
    assert p.values(p.log_scales-np.array(sol.widths)*math.log(2)).max() <= 1e-10


def test_corrupt_and_invalid_parent_streams():
    event = ((1., .1, .2), (2., .11, .201), (3., .12, .2))
    ctx = Context(event, G, local=True, shared=True, tree=True)
    from physcompress.codec_e2 import encode_file
    blob, _ = encode_file([ctx.encode(next(ctx.uniform_plans()))])
    with pytest.raises(ValueError, match="checksum"):
        decode_file(blob[:-1] + bytes([blob[-1] ^ 1]))
    with pytest.raises(ValueError):
        decode_file(zstd_wrap(blob)[:-2])
    body = bytearray(blob[:-4])
    body[HEADER.size + 6] |= 0b11000000
    with pytest.raises(ValueError, match="parent|cycle"):
        decode_file(seal(body))
