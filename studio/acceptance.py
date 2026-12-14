"""Offline acceptance driver for the actual Qt worker queue. Only writes inside a new profile."""
import json,time,traceback,sys,os
from pathlib import Path


def exercise(app,w,config):
    cfg=json.loads(config.read_bytes())
    folder=w.home/"acceptance"
    folder.mkdir()
    images=folder/"screens"
    images.mkdir()
    results=[]
    errors=[]
    sys.excepthook=lambda *args:errors.append("".join(traceback.format_exception(*args)))
    def check(ok,reason):
        if not ok:
            raise ValueError(reason)
    def wait():
        end=time.monotonic()+3600
        while w.queue.running:
            app.processEvents()
            time.sleep(.05)
            check(time.monotonic()<end,"timeout")
        app.processEvents()
        check(not errors,str(errors))
    def collect(job,expected="Completed"):
        results.append({k:v for k,v in job.items() if k!="log"})
        (folder/"results.json").write_text(json.dumps(results,indent=2))
        check(job["state"]==expected,str(job.get("error",job["state"])))
    def job(mode,status="Completed",**add):
        j=w.queue.enqueue(dict(w.request(mode),**add))
        wait()
        collect(j,status)
        return j
    def shot(i):
        w.nav.setCurrentRow(i)
        app.processEvents()
        app.processEvents()
        check(w.grab().save(str(images/(str(i+1).zfill(2)+".png"))),"screenshot")
    try:
        check(w.pages.count()==10 and w.nav.currentRow()==9,"first launch")
        shot(9)
        w.demo()
        wait()
        collect(w.queue.jobs[-1])
        w.window_size.setValue(48)
        j=job("compress")
        check(j["measurement"]["events"]==96,"demo")
        for ext in ("json","summary","html"):
            w.write(ext,folder/("report."+("csv" if ext=="summary" else ext)))
        shot(0)
        shot(2)
        job("decode")
        shot(3)
        job("external")
        shot(4)
        job("analysis")
        shot(5)
        w.write("points",folder/"plot.csv")
        w.write("figure",folder/"plot.svg")
        for ext in ("root","json"):
            job("export",destination=str(folder/("export."+ext)))
        job("benchmark")
        shot(6)
        shot(7)
        shot(8)
        blob=Path(w.art.text())
        bad=folder/"truncated"
        bad.write_bytes(blob.read_bytes()[:-1])
        job("decode","Failed",artifact=str(bad))
        job("compress","Failed",reserve=999999,artifact=str(folder/"low"))
        missing=str(folder/"missing.exe")
        os.environ["PHYSCOMPRESS_NATIVE"]=missing
        try:
            job("compress","Failed",artifact=str(folder/"recovered"))
        finally:
            os.environ.pop("PHYSCOMPRESS_NATIVE",None)
        job("compress",artifact=str(folder/"recovered"))
        p=folder/"legacy.json"
        p.write_text('{"unit":"GeV","events":[[],[[1,0,0,0],[2,0,1,0]]]}')
        w.src.setText(str(p))
        w.length.setValue(2)
        w.method.setCurrentIndex(3)
        job("compress")
        job("decode")
        if cfg.get("paths"):
            w.batch.clear()
            w.picker.clear()
            w.add_files(cfg["paths"])
            wait()
            collect(w.queue.jobs[-1])
            shot(1)
            w.method.setCurrentIndex(0)
            w.length.setValue(64)
            job("compress")
            job("decode")
            job("external")
            job("analysis")
            w.window_size.setValue(1000)
            w.method.setCurrentIndex(1)
            w.all_events.setChecked(True)
            r=dict(w.request("compress"),artifact=str(folder/"resume.mw"))
            pending=w.queue.enqueue(r)
            end=time.monotonic()+120
            while w.queue.running and time.monotonic()<end:
                app.processEvents()
                time.sleep(.05)
                if list(Path(r["temp"]).glob("pc-*/*.mw")):
                    w.queue.cancel(pending)
                    break
            wait()
            collect(pending,"Cancelled")
            r["length"]=w.length.value()
            check(job("compress",artifact=r["artifact"])["measurement"]["resumed"]>0,"resume")
            i=len(w.queue.jobs)
            w.enqueue_all()
            wait()
            for j in w.queue.jobs[i:]:
                collect(j)
            check(len(w.queue.jobs)-i==len(cfg["paths"]),"batch")
            for j in w.queue.jobs[i:i+len(cfg["paths"])]:
                w.src.setText(j["req"]["source"])
                w.art.setText(j["output"])
                job("decode")
                job("external")
        check(not errors,str(errors))
        (folder/"passed").write_text(str(len(results)))
        return 0
    except Exception:
        (folder/"error").write_text(traceback.format_exc()+"\n".join(errors))
        return 1
