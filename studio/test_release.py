import json,struct
from pathlib import Path
from dataclasses import asdict
import pytest
from studio.release_jobs import process
from studio.release_engine import DEMO,REG,frames,inspect,Scope,catalog
from studio.accounting import accounting
from physcompress.atlas.windows42 import canonical,sha


def task(tmp_path,**kw):
    base=dict(mode="compress",method="rows",source=str(DEMO),temp=str(tmp_path),
              artifact=str(tmp_path/"result"),window=4,scope=asdict(Scope(count=8)),reserve=0,
              memory=1024,workers=1,threads=1)
    return dict(base,**kw)


def run(r,**kw):
    return process(dict(r,**kw),lambda *_:None)


def test_raw():
    x=accounting(1000000,5,12,24)
    assert x["ratio"]==.5 and x["saved_bytes"]==-12 and x["reduction_pct"]==-100
    s=json.loads(Path("results/e4/accounting/summary.json").read_bytes())
    assert s["raw_bytes"]==50601872 and s["native_bytes"]==29534632
    assert s["strict"]==24315658 and s["saved_bytes"]==26286214


def test_registry():
    assert len(REG)==43 and len(catalog())==55620
    for h,v in REG.items():
        assert h==v["policy"]["source"] and v["digest"]==sha(canonical(v["policy"]))
    assert inspect(DEMO)["entries"]==96


@pytest.mark.parametrize("method",["rows","shuffle"])
def test_exact_and_export(tmp_path,method):
    r=task(tmp_path,method=method)
    a=run(r)
    assert a["complete_bytes"]==Path(r["artifact"]).stat().st_size
    assert a["raw_bytes"]>a["native_bytes"] and a["events"]==8
    assert run(r,mode="external")["physical"]==0
    data=run(r,mode="decode")
    assert data["events"]==8 and len(data["records"])==8
    for ext in ("root","json"):
        out=tmp_path/("export."+ext)
        run(r,mode="export",destination=str(out))
        assert out.is_file()
        with pytest.raises(ValueError):
            run(r,mode="export",destination=str(out))
    with pytest.raises(ValueError):
        run(r)


def test_checkpoint_resume(tmp_path):
    r=task(tmp_path)
    def cancel(i,n,label):
        if i==4:
            raise InterruptedError
    with pytest.raises(InterruptedError):
        process(r,cancel)
    assert not Path(r["artifact"]).exists()
    assert run(r)["resumed"]==1


def test_reject(tmp_path):
    r=task(tmp_path)
    with pytest.raises(ValueError):
        run(r,reserve=10**9)
    run(r)
    p=Path(r["artifact"])
    data=p.read_bytes()
    for tampered in (data[:7],data[:-1],data+data,data[:25]+b"X"+data[26:],data[:len(data)//3]):
        p.write_bytes(tampered)
        with pytest.raises((ValueError,struct.error)):
            list(frames(p))


def test_groups(tmp_path):
    a=run(task(tmp_path,scope=asdict(Scope(count=4,groups="0010"))))
    assert a["objects"]==8 and a["native_bytes"]==128


def test_strict(tmp_path):
    from studio.native import executable
    if not executable().is_file():
        pytest.skip("packaged native worker required")
    r=task(tmp_path,method="strict")
    a=run(r)
    assert a["physical"]==8
    assert run(r,mode="analysis")["pairs"]==a["pairs"]
    table=run(r,mode="benchmark")["table"]
    assert table[0]["method"]=="rows" and len({x["raw_bytes"] for x in table})==1
