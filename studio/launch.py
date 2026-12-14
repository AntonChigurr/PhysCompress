import os,sys,json,traceback,time
from pathlib import Path

def worker(folder):
    from studio.release_jobs import process,svc
    base=Path(folder)
    last=0
    try:
        r=json.loads((base/"job").read_bytes())
        def tick(i,n,text):
            nonlocal last
            if (base/"cancel").exists():
                raise InterruptedError("Cancelled")
            if svc.peak()>r["memory"]*2**20:
                raise MemoryError("Worker memory target exceeded. Retry with smaller windows or fewer jobs.")
            now=time.monotonic()
            if now-last>.2 or i==n or r.get("level")=="Detailed":
                last=now
                with (base/"log").open("a") as f:
                    f.write(json.dumps([i,n,text])+"\n")
        tick(0,1,"Starting")
        result=process(r,tick)
        (base/"result").write_text(json.dumps(result,allow_nan=False),encoding="utf8")
        return 0
    except BaseException as exc:
        (base/"error").write_text(traceback.format_exc(),encoding="utf8")
        return 2 if isinstance(exc,InterruptedError) else 1


def main():
    for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
        os.environ[k]="1"
    if "--worker" in sys.argv:
        return worker(sys.argv[-1])
    from PySide6.QtWidgets import QApplication
    from studio.desktop import Desktop
    app=QApplication(sys.argv)
    home=Path(os.environ.get("PHYS_STUDIO_HOME",Path.home()/".physcompress-rc1"))
    w=Desktop(home)
    w.show()
    if "--acceptance" in sys.argv:
        from studio.acceptance import exercise
        return exercise(app,w,Path(sys.argv[-1]))
    return app.exec()


if __name__=="__main__":
    sys.exit(main())
