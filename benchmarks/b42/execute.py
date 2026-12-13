"""Bounded one-reader acquisition and atomic publication. Run inside the pinned WSL environment."""
from .register import *
from .worker import job
from .stats import ALL
from concurrent.futures import ProcessPoolExecutor,as_completed,ThreadPoolExecutor
from contextlib import ExitStack
import traceback,threading,psutil,uuid

B=OUT/"benchmarks"
ART=CACHE/"outputs"


def result(i,suffix=""):
    return B/(str(i).zfill(3)+suffix+".json.gz")


def verify(row,w,folder):
    check(row["window"]==w and row["verified"] and set(row["methods"])==set(ALL),"scope")
    for k,v in row["methods"].items():
        p=folder/digest(pack(w))/(k+".mw")
        check(p.stat().st_size==v["bytes"] and digest(p.read_bytes())==v["sha"],"output "+k)
    stats=row["methods"]["strict"]["stats"]
    check(stats["events"]==1000 and row["objects"]==stats["objects"] and
          stats.get("causal",0)+stats.get("signed",0)==1000,"certificate coverage")


def read(i,suffix=""):
    return json.loads(gzip.decompress(result(i,suffix).read_bytes()))


def publish(i,row,suffix=""):
    target=result(i,suffix)
    with tempfile.NamedTemporaryFile(dir=B,delete=False) as f:
        f.write(gzip.compress(pack(row),mtime=0))
        f.flush()
        os.fsync(f.fileno())
    Path(f.name).replace(target)
    check(pack(read(i,suffix))==pack(row),"completion")


def timed(i,w,path,ids):
    ref=read(i)
    for n in range(4):
        suffix="-t"+str(n)
        folder=ART/suffix
        if result(i,suffix).exists():
            row=read(i,suffix)
        else:
            row=job(w,path,folder,ids)
        verify(row,w,folder)
        check(row["input"]==ref["input"] and all(row["methods"][k]["sha"]==ref["methods"][k]["sha"]
              for k in ALL),"repeat divergence")
        publish(i,row,suffix)


def stage(r,stack,base):
    for attempt in range(2):
        try:
            path,h=stack.enter_context(acquire(r,"execution",base))
            break
        except Exception:
            if attempt or time.time()>=END:
                raise
    check(h==r["sha"],"source drift")
    return path


def run(plan):
    base=sum(p.stat().st_size for p in Path("tmp").rglob("*.root"))
    guard(1<<30)
    ART.mkdir(exist_ok=True)
    pending=[]
    for j,r in enumerate(plan["files"]):
        batch=[]
        for i in range(j*5,j*5+5):
            w=plan["windows"][i]
            if result(i).exists():
                verify(read(i),w,ART)
            else:
                batch.append(i)
        if batch or any(i in plan["timing"] and not result(i,"-t3").exists() for i in range(j*5,j*5+5)):
            pending.append((j,r,batch))
    with ExitStack() as outer:
        workers=outer.enter_context(ProcessPoolExecutor(max_workers=5))
        reader=outer.enter_context(ThreadPoolExecutor(max_workers=1))
        def queue(k):
            s=outer.enter_context(ExitStack())
            return reader.submit(stage,pending[k][1],s,base),s
        if pending:
            future,stack=queue(0)
        for k,(j,r,batch) in enumerate(pending):
            path=future.result()
            current=stack
            ids=identities(r)
            if k+1<len(pending):
                future,stack=queue(k+1)
            jobs={workers.submit(job,plan["windows"][i],path,ART,ids[i%5*1000:(i%5+1)*1000]):i for i in batch}
            for f in as_completed(jobs):
                i=jobs[f]
                row=f.result()
                verify(row,plan["windows"][i],ART)
                publish(i,row)
                print(i,"verified",round(row["seconds"],1),flush=True)
            if j*5 in plan["timing"]:
                timed(j*5,plan["windows"][j*5],path,ids[:1000])
            check(digest(path.read_bytes())==r["sha"],"source changed")
            current.close()
            print("complete",r["cluster"],flush=True)


def gate(commit):
    def git(*args):
        return subprocess.check_output(["git",*args]).strip()
    check(len(commit)==40 and git("rev-parse","refs/remotes/origin/main").decode()==commit,"remote tracking branch")
    check(git("show",commit+":"+str(PLAN))==PLAN.read_bytes(),"registration")
    plan=load(PLAN)
    check(plan["software"]==software(),"code changed")
    for name,h in plan["metadata"].items():
        check(digest((M/name).read_bytes())==h,"metadata "+name)
    check(pack(select_files())==pack([plan[k] for k in ("files","policies","windows")]),"schedule")
    return plan


def monitor(stop,r):
    proc=psutil.Process()
    while not stop.wait(.5):
        mem=0
        for p in [proc,*proc.children(recursive=True)]:
            try:
                mem+=p.memory_info().rss
            except psutil.Error:
                pass
        r["rss"]=max(r["rss"],mem)
        r["samples"]+=1


if __name__=="__main__":
    plan=gate(sys.argv[1])
    record=dict(start=time.time(),rss=0,samples=0,registration=sys.argv[1])
    log=LOG/("session-"+uuid.uuid4().hex+".json")
    atomic(log,record)
    stop=threading.Event()
    thread=threading.Thread(target=monitor,args=(stop,record),daemon=True)
    thread.start()
    try:
        run(plan)
        record["status"]="completed"
    except BaseException:
        record.update(status="interrupted",detail=traceback.format_exc())
        raise
    finally:
        stop.set()
        thread.join()
        record.update(end=time.time())
        atomic(log,record)

