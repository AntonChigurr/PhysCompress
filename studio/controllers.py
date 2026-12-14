"""Persist terminal and running job states, isolate worker lifetime."""
import json,sys,tempfile,time,uuid
from datetime import datetime
from pathlib import Path
from PySide6.QtCore import QObject,QProcess,QTimer,Signal

def stamp():
    return datetime.now().astimezone().isoformat(timespec='seconds')

class Queue(QObject):
    changed=Signal()
    ready=Signal(dict,dict)
    def __init__(self,home):
        super().__init__()
        self.path=home/'history.json'
        self.jobs=json.loads(self.path.read_bytes()) if self.path.exists() else []
        for j in self.jobs:
            if j['state'] in ('Running','Queued','Stopping'):
                j.update(state='Interrupted',finish=stamp())
        self.running={}
        self.timer=QTimer(self)
        self.timer.timeout.connect(self.poll)
        self.timer.start(250)

    def save(self):
        tmp=self.path.with_suffix('.tmp')
        tmp.write_text(json.dumps(self.jobs),encoding='utf8')
        tmp.replace(self.path)
        self.changed.emit()

    def enqueue(self,req):
        job=dict(id=uuid.uuid4().hex,req=req,state='Queued',log=[],created=stamp())
        self.jobs.append(job)
        self.save()
        self.advance()
        return job

    def advance(self):
        for j in self.jobs:
            if j['state']!='Queued':
                continue
            req=j['req']
            if len(self.running)>=min([4,req['workers']]+[x[0]['req']['workers'] for x in self.running.values()]):
                break
            tmp=tempfile.TemporaryDirectory(dir=req['temp'])
            base=Path(tmp.name)
            (base/'job').write_text(json.dumps(req),encoding='utf8')
            p=QProcess(self)
            p.setStandardErrorFile(str(base/'stderr'))
            j.update(start=stamp(),state='Running')
            self.running[j['id']]=(j,p,tmp,base,time.monotonic())
            p.finished.connect(lambda code,status,key=j['id']:self.finish(key,code))
            p.errorOccurred.connect(lambda err,key=j['id']:self.launch_error(key,err))
            args=[] if getattr(sys,'frozen',False) else ['-m','studio.launch' if req.get('release') else 'studio.app']
            p.start(sys.executable,args+['--worker',str(base)])
            self.save()

    def launch_error(self,key,err):
        if err==QProcess.FailedToStart:
            self.finish(key,1)

    def poll(self):
        for j,p,tmp,base,start in self.running.values():
            j['elapsed']=round(time.monotonic()-start,2)
            if (base/'log').exists():
                lines=(base/'log').read_text(encoding='utf8').splitlines()
                for line in lines[len(j['log']):]:
                    try:
                        j['log'].append(json.loads(line))
                    except ValueError:
                        break
        if self.running:
            self.changed.emit()

    def cancel(self,j):
        if j['state']=='Queued':
            j.update(state='Cancelled',finish=stamp())
        elif j['state']=='Running':
            j['state']='Stopping'
            (self.running[j['id']][3]/'cancel').touch()
        self.save()

    def finish(self,key,code):
        self.poll()
        j,p,tmp,base,_=self.running.pop(key)
        j['finish']=stamp()
        if code==0 and (base/'result').exists():
            result=json.loads((base/'result').read_bytes())
            j.update(state='Completed',backend=result.get('backend','Python reference'),output=result.get('artifact',''),status=result.get('status',''))
            if 'native_seconds' in result:
                j['timings']={k:result[k] for k in ('native_seconds','python_and_io_seconds','exchange_seconds')}
                j['log'].append([1,1,'Job timing '+json.dumps(j['timings'])])
            if j['req']['mode']=='compress' and 'raw_bytes' in result:
                j['measurement']=result
            if j['req'].get('release') and j['req']['mode']=='benchmark':
                j['benchmark']=[{k:x.get(k) for k in ('method','raw_bytes','bytes','encode_s','verify_s','elapsed_s','peak_MiB')} for x in result['table']]
            if j['req'].get('release') and j['req']['mode'] in ('decode','analysis','external'):
                j['readback']={k:result.get(k) for k in ('events','objects','pairs','physical','elapsed_s','peak_MiB','artifact_sha256')}
            self.ready.emit(j,result)
        else:
            j['state']='Cancelled' if code==2 and j['state']=='Stopping' else 'Failed'
            j['error']=''.join((base/f).read_text(encoding='utf8',errors='replace') for f in ('error','stderr') if (base/f).exists())[-5000:]
        tmp.cleanup()
        p.deleteLater()
        self.save()
        self.advance()
