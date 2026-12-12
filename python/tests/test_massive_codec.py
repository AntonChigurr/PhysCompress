import math
import struct
import zlib

import pytest

from physcompress import codec as c, codec_v4 as v, codec_e2 as geo
from physcompress.verify_massive import verify


@pytest.mark.parametrize("m,tag", [([],0),([0.]*7,0),([1.],1),([3.]*8,3),
                                 ([1.,2.,3.],1),([0.]*9+[5e-324],2),
                                 ([1.,0.,2.,1.]*12,4),([1e308,5e-324],1)])
def test_mass_modes(m,tag):
    code, data = v.mass_block(m)
    assert code == tag
    out, _ = v.read_mass(data,len(m),v.mass_class(m),tag)
    assert b"".join(map(v.WORD.pack,out)) == b"".join(map(v.WORD.pack,m))


def test_hand_built_v4_and_lsb():
    # Two triples, one positive mu at ordinal 1. No serializer calls.
    header = struct.pack("<4sBBQQ6d3B",b"PHYC",4,0,1,2,0,0,0,24,4,4,0,0,0)
    record = struct.pack("<IBBIBI6dBd",68,2,2,53,0,2,1,2,3,4,5,6,2,7)
    raw = header+record
    blob = raw+struct.pack("<I",zlib.crc32(raw))
    assert v.decode_file(blob) == (((1.,2.,3.,0.),(4.,5.,6.,7.)),)
    assert v.pack_lsb([0,1,2,1],2) == b"\x64"
    assert v.read_mass(struct.pack("<I3dB",3,0,1,2,0x64),4,2,4)[0] == [0,1,2,1]


@pytest.mark.parametrize("data,n,cls,tag", [
    (b"",1,1,0), (b"",1,2,5), (struct.pack("<d",-0.),1,1,1),
    (struct.pack("<d",math.nan),1,1,1), (b"\x01"+bytes(8),1,1,2),
    (b"\x81"+struct.pack("<d",1),1,1,2),
    (struct.pack("<I3dB",3,1,2,3,0x34),3,1,4),
    (struct.pack("<I2dB",2,1,1,2),2,1,4),
    (struct.pack("<I2dB",2,1,2,0),2,1,4),
    (struct.pack("<I",2**32-1),1,1,4)])
def test_bad_mass(data,n,cls,tag):
    with pytest.raises(ValueError):
        v.read_mass(data,n,cls,tag)


def test_integrity_and_counts():
    geom = geo.raw_record([(1.,0.,0.)]).data
    data = v.assemble([v.frame(geom,[1.])],1)
    for blob in (data[:-1],data+b"x",data[:14]+b"z"+data[15:],
                 c.zstd_wrap(data)+b"x",c.zstd_wrap(data)[:-1],
                 c.seal(data[:-4]+b"x"),v.assemble([v.frame(geom,[1.])],0),
                 v.assemble([v.frame(geom,[1.])],2),v.assemble([v.frame(geom+b"x",[1.])],1)):
        with pytest.raises(ValueError):
            v.decode_file(blob)
    for offset,value in [(73,2**32-1),(79,2**32-1),(84,2**32-1)]:
        bad = bytearray(data[:-4])
        struct.pack_into("<I",bad,offset,value)
        with pytest.raises(ValueError):
            v.decode_file(c.seal(bad))


@pytest.mark.parametrize("parents",[0x90,0xf0,0x60])
def test_bad_topology(parents):
    # 1 -> 2 -> 1, absent parents, or self loops.
    geom = struct.pack("<BIBB",2,3,0,parents)+bytes(3)
    with pytest.raises(ValueError,match="topology"):
        v.decode_file(v.assemble([v.frame(geom,[0.]*3)],3))


@pytest.mark.parametrize("axis,value", [(0,1.02),(1,.003),(2,-.002),(3,1.00001)])
def test_corruption_with_recomputed_crc(axis,value):
    geom = geo.raw_record([(1.,0.,0.)]).data
    blob = bytearray(v.assemble([v.frame(geom,[1.])],1)[:-4])
    struct.pack_into("<d",blob,88+8*axis,value)
    out,masks,_,_ = v.decode(c.seal(blob))
    assert not verify([[(1,0,0,1)]],out,escapes=masks).accepted


def test_legacy():
    from physcompress.codec_a import Record, encode_v2
    e = [(1.,2.,3.)]
    raw = c.raw_encode([e])[0]
    one = c.encode_records([(0,1,[],c.F64.pack(*e[0]))],c.Domains(),0)[0]
    two = encode_v2([Record(0,1,b"",c.F64.pack(*e[0]))],c.Domains(),(8,8,8))[0]
    three = geo.encode_file([geo.raw_record(e)])[0]
    for blob in (raw,one,two,three):
        assert v.decode_file(c.zstd_wrap(blob)) == (((1.,2.,3.,0.),),)


def test_compressed_and_untrusted_limits():
    import zstandard
    tiny = v.assemble([],0)
    for invalid in (zstandard.ZstdCompressor().compress(tiny),
                    zstandard.ZstdCompressor(write_content_size=False).compress(tiny),
                    c.zstd_wrap(c.zstd_wrap(tiny)), v.assemble([],v.MAX_PARTICLES+1)):
        with pytest.raises(ValueError):
            v.decode_file(invalid)
    for n in (v.MAX_PACKED+1,2**32-1):
        geometry = c.EVENT.pack(1,n)+bytes(4)
        with pytest.raises(ValueError):
            v.decode_file(v.assemble([v.frame(geometry,[])],min(n,v.MAX_PARTICLES)))


def test_nonzero_reserved_invalid_kind_and_group():
    geom = c.EVENT.pack(1,2)
    for tail in (bytes([16]), bytes([2])+c.COUNT.pack(0),
                 bytes([2])+c.COUNT.pack(2),bytes([4]),bytes([0,62])):
        with pytest.raises(ValueError):
            v.decode_file(v.assemble([v.frame(geom+tail,[0,0])],2))
    wrong = bytearray(v.assemble([],0)[:-4])
    wrong[72] = 1
    with pytest.raises(ValueError):
        v.decode_file(c.seal(wrong))


def test_nontrivial_v3_compatibility():
    from physcompress.e21 import encode
    from physcompress.verify import Guarantees
    event = ((.25,.3,.7),(10.,.3,.7),(2.,0.,0.))
    data = encode([event],Guarantees())[0]
    expected = tuple(tuple((*p,0.) for p in e) for e in geo.decode_file(data))
    assert v.decode_file(data) == expected
