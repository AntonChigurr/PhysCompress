import gzip
import json
import pytest
from benchmarks.b42 import sample as b, stats
from physcompress.atlas.windows42 import validate, registry, select


def test_guarded_blocks():
    groups=list(b.blocks(range(1,27),{6}))
    assert groups==[(2,[11,12,13,14,15]),(3,[16,17,18,19,20]),(4,[21,22,23,24,25])]
    assert list(b.blocks(reversed(range(1,27)),{6}))==groups


def test_transfer_ceiling():
    b.allowance(1,b.BUDGET-1)
    with pytest.raises(ValueError):
        b.allowance(1,b.BUDGET)


def test_atomic_completion(tmp_path):
    p=tmp_path/"record"
    b.atomic(p,{"done":True})
    with pytest.raises(ValueError):
        b.atomic(p,{"bad":float("nan")})
    assert b.load(p)=={"done":True}


def test_registered_screen():
    plan=b.load(b.M/"plan.json")
    ws=plan["windows"]
    validate(ws)
    idx=registry(plan["policies"],{w["policy"] for w in ws})
    assert len(idx)==40 and all(select(w,idx) for w in ws)
    assert all(sum(w["stratum"]==y for w in ws)==100 for y in ("2015","2016"))
    assert all(b.digest((b.M/key).read_bytes())==v for key,v in plan["metadata"].items())
    reports=b.load(b.M/"inspections.json")
    seen=set()
    prior=b.EXPOSED.union(*(v["mini/runNumber"] for v in b.load(b.M/"prior.json").values()))
    for j,r in enumerate(plan["files"]):
        row=reports[r["file"]]
        assert row["status"]=="eligible" and not row["missing"] and r["run"] not in prior
        assert len([s for s in row["reads"] if s.startswith("CollectionTree/")])==3
        starts=sorted(range(0,r["entries"]-999,1000),key=lambda i:b.rank("start",r["sha"],i))[:5]
        assert starts==[w["start"] for w in ws[j*5:j*5+5]]
        buf=(b.M/(r["file"]+".json.gz")).read_bytes()
        assert b.digest(buf)==r["ids"]
        ids=json.loads(gzip.decompress(buf))
        assert [x[0] for x in ids]==[k for i in starts for k in range(i,i+1000)]
        seen.update((x[1],x[2]) for x in ids)
    assert len(seen)==200000


def test_paired_reselection_and_zero():
    records=[]
    for year in ("a","b"):
        for i in range(2):
            w=dict(stratum=year,cluster=year+str(i),sha=year+str(i),start=0,count=1000)
            sizes=[110,90,100+20*i,120-20*i,140,150,108,105,106,107]
            m={k:dict(bytes=v,fallback=0) for k,v in zip(stats.ALL,sizes)}
            records.append(dict(methods=m,window=w))
    out,reps=stats.paired(records)
    assert out["lower"][:2]==[.1,None] and not out["primary"]["passed"]
    assert len(reps)==10000 and out["estimate"][0]>.18
    assert out["lower"][-1]==1/7


def test_missing_method():
    with pytest.raises(KeyError):
        stats.vector({"methods":{}})

def test_b42_evidence():
    from benchmarks.b42.reconcile import reconcile
    reconcile()


def test_b42_aggregate_and_bounds():
    import csv
    from benchmarks.b42.report import record, group, S, F
    rows=[record(i) for i in range(200)]
    with (S/"aggregate.csv").open() as source:
        ref=list(csv.DictReader(source))[-1]
    actual=group("all",rows)
    assert {k:str(v) for k,v in actual.items()}==ref
    result,draws=stats.paired(rows)
    assert json.loads(b.pack(result))==b.load(S/"bounds.json")["1"]
    with (F/"05_bootstrap.csv").open() as source:
        assert [list(map(float,row.values())) for row in csv.DictReader(source)]==draws
    assert len(list(F.glob("*.svg")))==len(list(F.glob("*.png")))==len(list(F.glob("*.csv")))==16
