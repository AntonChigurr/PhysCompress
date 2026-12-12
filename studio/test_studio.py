"""Run with python -m pytest studio python/tests."""
import json,os,time
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
import pytest
import numpy as np
import uproot
from PySide6.QtWidgets import QApplication
from studio.ui import Window
from studio import services as s
from studio.models import Scope
from studio.controllers import Queue
from physcompress.atlas.ingest import Event,WIDTH
from dataclasses import asdict
from pathlib import Path

@pytest.fixture(scope='session')
def app():
    return QApplication.instance() or QApplication([])

@pytest.fixture
def w(app,tmp_path):
    window=Window(tmp_path)
    yield window
    window.close()

@pytest.fixture
def req(w,tmp_path):
    source=tmp_path/'source.json'
    source.write_text('{"unit":"GeV","events":[[],[[1,0,0,0],[2,0,1,0]]]}')
    w.src.setText(str(source))
    w.count.setValue(2)
    w.block.setValue(1)
    return w.request('compress')

@pytest.fixture
def atlas(monkeypatch,req):
    path=Path(req['source'])
    path.write_bytes(b'root')
    def sample(path,n,start):
        out=[]
        for i in range(start,start+n):
            groups=[np.empty((0,w),dtype='<f4') for w in WIDTH]
            groups[2]=np.array([[30000.,0.,0.,0.],[9000.,.1,.1,0.]],dtype='<f4')
            if i==1:
                groups[1]=np.array([[3.,.2,.3]],dtype='<f4')
            out.append(Event(i,8,9,2**45+i,tuple(groups),b'met'))
        return out
    monkeypatch.setattr(s,'research',sample)
    return req

def run(req,**args):
    return s.PythonBackend().run(dict(req,**args),lambda *a:None)

def test_start(w):
    assert w.pages.count()==9 and not w.latest
    assert not w.tables['session'].rows

def test_settings(w,tmp_path):
    w.theme.setCurrentIndex(1)
    w.settings()
    other=Window(tmp_path)
    assert other.theme.currentIndex()==1
    other.close()

def test_dataset(req):
    assert run(req,mode='inspect')['entries']==2

def test_schema(tmp_path):
    path=tmp_path/'x.root'
    with uproot.recreate(path) as f:
        f.mktree("CollectionTree",{"run":"uint32"})
    info=s.inspect(path)
    assert info['trees']['CollectionTree']['types']['run']=='uint32_t' and 'Muons.m' in info['missing']

@pytest.mark.parametrize('bad',[dict(block=0),dict(count=1001),dict(tol='99'),dict(factor='1.02'),dict(slope='.002'),dict(groups='0000')])
def test_scope(bad):
    with pytest.raises(ValueError):
        Scope(**bad)

@pytest.mark.parametrize('method',s.PACK)
def test_canonical(req,method):
    progress=[]
    r=s.PythonBackend().run(dict(req,method=method),lambda *x:progress.append(x))
    assert r['pairs']==1 and r['physical']==2 and len(progress)>3
    assert run(req,mode='decode')['records'][0]['canonical']==()
    assert run(req,mode='canonical')['physical']==2
    path=Path(req['artifact'])
    path.write_bytes(path.read_bytes()[:-1])
    with pytest.raises(ValueError):
        run(req,mode='canonical')

@pytest.mark.parametrize('method',s.LOSS+s.PACK+('auto',))
def test_orchestration(atlas,method,tmp_path,w):
    r=run(atlas,method=method)
    assert r['bytes']==Path(atlas['artifact']).stat().st_size
    assert r['events']==2 and r['objects']==5
    if method=='auto':
        assert len(r['table'])==3 and r['bytes']==min(v['bytes'] for v in r['table'])<=r['table'][0]['bytes']
    if method in s.LOSS:
        assert r['physical']==0 and r['lossless']==2
    if method in s.PACK:
        assert r['lossless']==1 and r['unsupported']=={'missing_total_energy_and_mass':1}
    a=run(atlas,mode='analysis')
    assert a['records'][1]['event']==2**45+1 and len(a['series']['pt'])==5
    w.art.setText(atlas['artifact'])
    w.receive({'req':dict(atlas,mode='analysis')},a)
    if method in s.PACK:
        assert '1 lossless' in w.ver.text()
    w.write('verification',tmp_path/'report.json')
    assert json.loads((tmp_path/'report.json').read_text())['observed']['events']==2

@pytest.mark.parametrize('m',('px_fast','v4_scalar'))
def test_legacy(req,m,tmp_path):
    data=s.massive.read(Path(req['source']))
    blob=s.encode_block(None,data,m,Scope().guarantees(),None)
    path=tmp_path/'legacy.bin'
    path.write_bytes(blob)
    assert run(req,mode='canonical',artifact=str(path))['pairs']==1

def test_legacy_at1(atlas):
    path=Path(atlas['source'])
    scope=Scope(count=2)
    ev,p=next(s.windows(path,scope,lambda *a:None))
    Path(atlas['artifact']).write_bytes(s.encode_block(ev,p,'px_fast',scope.guarantees(),s.digest(path)))
    assert run(atlas,mode='external')['physical']==1

def test_cancel_cleanup(req):
    def stop(i,n,msg):
        if msg.startswith('Encoding'):
            raise InterruptedError
    with pytest.raises(InterruptedError):
        s.PythonBackend().run(req,stop)
    assert not list(Path(req['temp']).iterdir()) and not Path(req['artifact']).exists()

def test_history_cancel(w,req,app,tmp_path):
    j=w.queue.enqueue(req)
    w.queue.cancel(j)
    limit=time.monotonic()+40
    while w.queue.running and time.monotonic()<limit:
        app.processEvents()
        time.sleep(.03)
    assert Queue(tmp_path).jobs[-1]['state']=='Cancelled'
    assert not Path(req['artifact']).exists() and not list(Path(req['temp']).iterdir())

def test_bad_input(req):
    Path(req['source']).write_text('{}')
    with pytest.raises(ValueError):
        run(req)


def test_wrong_original(req):
    run(req)
    path=Path(req['source'])
    path.write_bytes(path.read_bytes()+b' ')
    with pytest.raises(ValueError,match='hash mismatch'):
        run(req,mode='canonical')


def test_no_replace(req):
    dest=Path(req['artifact'])
    dest.write_bytes(b'previous')
    with pytest.raises(ValueError,match='exists'):
        run(req)
    assert dest.read_bytes()==b'previous'


def test_figure_exports(w,atlas,tmp_path):
    run(atlas)
    w.art.setText(atlas['artifact'])
    w.receive({'req':dict(atlas,mode='analysis')},run(atlas,mode='analysis'))
    for ext in ('png','svg'):
        path=tmp_path/('plot.'+ext)
        w.write('figure',path)
        assert path.stat().st_size>1000
    w.write('report',tmp_path/'results.md')
    assert 'Observed results' in (tmp_path/'results.md').read_text(encoding='utf8')


def test_block_accounting(atlas):
    r=run(atlas)
    cost=r['accounting']
    assert cost['wrapped']==Path(atlas['artifact']).stat().st_size
    assert cost['inner']==sum(x for k,x in cost.items() if k not in ('inner','wrapped','envelope'))
    assert cost['envelope']==r['bytes']-sum(len(blob) for _,blob,_ in s.frames(Path(atlas['artifact'])))


def test_manifest_and_history(w):
    r=s.inspect(s.RES/'80001.json')
    assert r['download']==55200147
    for i in range(1,5):
        w.history.setCurrentIndex(i)
        assert w.tables['bench'].rows


def test_failure_export(w,req,tmp_path):
    w.art.setText(req['artifact'])
    w.queue.jobs.append(dict(req=dict(req,mode='canonical'),state='Failed',error='corrupt'))
    w.write('verification',tmp_path/'failure.json')
    assert json.loads((tmp_path/'failure.json').read_bytes())['verification']=='Not certified'
