from .widgets import *
from .models import *
from .controllers import Queue
from . import VERSION
from .native import BACKENDS
from dataclasses import asdict
from PySide6.QtGui import QIcon
import tempfile

PAGES=['Overview','Datasets','Compression','Decompression','Verification','Physics Analysis','Benchmarks','Jobs and Logs','Settings']
DESCRIPTIONS=['Current session   /   Selected payload only','Local files and CERN Open Data   /   Drag a file here',
              'Ordered event blocks   /   Independent checks before publication','Inspect and export selected data',
              'Recompute against the original source','Matched distributions   /   GeV and radians',
              'Complete files   /   Matched input and scope','Local queue   /   Isolated Python workers','Local preferences   /   No credentials']
def split(a,b,sizes=(500,500),orientation=Qt.Horizontal):
    w=QSplitter(orientation)
    w.addWidget(a)
    w.addWidget(b)
    w.setSizes(sizes)
    return w

def panel(title,*children):
    box=QGroupBox(title)
    layout=QVBoxLayout(box)
    for w in children:
        layout.addWidget(w)
    return box

def summary(r):
    return {k:v for k,v in r.items() if k not in ('records','series','trees','table')}

class Window(QMainWindow):
    def __init__(self,home):
        super().__init__()
        self.setWindowTitle('PhysCompress Studio   •   '+VERSION)
        self.setWindowIcon(QIcon(str(RES/'studio.ico')))
        self.resize(1240,780)
        self.setAcceptDrops(True)
        home.mkdir(parents=True,exist_ok=True)
        self.home=home
        self.prefs=home/'settings.json'
        prefs=json.loads(self.prefs.read_bytes()) if self.prefs.exists() else {}
        self.data={}
        self.latest={}
        self.queue=Queue(home)
        self.nav=QListWidget()
        self.nav.setObjectName('rail')
        self.nav.addItems([f'{i+1:02}    {x}' for i,x in enumerate(PAGES)])
        self.nav.setFixedWidth(205)
        self.pages=QStackedWidget()
        self.title=QLabel()
        self.title.setObjectName('title')
        self.subtitle=QLabel()
        self.subtitle.setObjectName('hint')
        brand=QLabel('  PC  PhysCompress     /     STUDIO    '+VERSION)
        brand.setObjectName('brand')
        self.notice=QLabel('Ready')
        self.progress=QProgressBar()
        self.progress.setMaximumWidth(200)
        self.notice.setMaximumWidth(720)
        self.progress.setValue(0)
        host=QWidget()
        body=QVBoxLayout(host)
        body.setContentsMargins(22,14,22,14)
        for x in [self.title,self.subtitle,self.pages,line(self.notice,None,self.progress)]:
            body.addWidget(x)
        self.setCentralWidget(line(self.nav,host))
        self.setMenuWidget(brand)
        self.nav.currentRowChanged.connect(self.navigate)
        self.src=QLineEdit()
        self.src.setPlaceholderText('Open PHYSLITE ROOT, canonical JSON, AT1, PHYC v4 or PX5')
        self.art=QLineEdit()
        self.art.setPlaceholderText('Compressed input path')
        self.dest=QLineEdit()
        self.backend=combo(BACKENDS,prefs.get('backend'))
        self.theme=combo(['Light','Dark'],prefs.get('theme','Light'))
        self.paths={k:QLineEdit(prefs.get(k,str(home/k))) for k in ('output','temp','cache')}
        self.threads=spin(1,8,prefs.get('threads',1))
        self.workers=spin(1,4,prefs.get('workers',1))
        self.mem=spin(256,4096,prefs.get('memory',1024))
        self.bins=spin(5,200,prefs.get('bins',35))
        self.method=combo(METHODS.values(),prefs.get('method'))
        self.tol=combo(TOLS,prefs.get('tol','1'))
        self.default_method=combo(METHODS.values(),self.method.currentText())
        self.default_tol=combo(TOLS,self.tol.currentText())
        self.start=spin(0,100000000,0)
        self.count=spin(1,1000,64)
        self.block=spin(1,64,64)
        self.factor=QLineEdit('1.01')
        self.slope=QLineEdit('0.001')
        self.groups=[QCheckBox(x) for x in GROUPS]
        for w in self.groups:
            w.setChecked(True)
        self.reps=spin(1,10,2)
        self.options={k:QCheckBox(k) for k in ('shuffle','native','columns','px_scalar','px_fast','v4_scalar','v4_geo')}
        for k in ('shuffle','px_fast'):
            self.options[k].setChecked(True)
        self.actions={}
        self.tables={k:Grid() for k in ('session','cost','schema','info','records','verification','metrics','bench','migration','jobs','candidates','meta')}
        t=self.tables
        def run(mode,label):
            self.actions[mode]=button(label,lambda:self.submit(mode),True)
            return self.actions[mode]
        def add(*children):
            page=QWidget()
            box=QVBoxLayout(page)
            box.setContentsMargins(0,8,0,0)
            box.setSpacing(12)
            for w in children:
                box.addWidget(w,int(isinstance(w,(QSplitter,QGroupBox,Grid))))
            scroll=QScrollArea()
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setWidgetResizable(True)
            scroll.setWidget(page)
            self.pages.addWidget(scroll)
        def save(kind,label):
            return button(label,lambda:self.save_dialog(kind))
        t['records'].cellDoubleClicked.connect(self.event_detail)
        self.report=QLabel('Open a dataset to begin.')
        self.report.setWordWrap(True)
        add(line(button('Open dataset',lambda:self.nav.setCurrentRow(1),True),save('report','Export Markdown'),None),
            self.report,split(panel('Session measurements',t['session']),panel('Byte accounting  /  Inner sections + complete output',t['cost'])),
            QLabel('Ratio = selected kinematic bytes / complete file bytes. Joint compression has no per-field wrapped sizes.'))
        self.filter=QLineEdit()
        self.filter.setPlaceholderText('Filter trees and branches')
        self.filter.textChanged.connect(self.filter_schema)
        add(line(self.src,button('Browse',self.choose_source),run('inspect','Inspect')),
            line(button('CERN 80001 • 55.2 MB',self.download),save('manifest','Export manifest'),None),
            split(panel('Source and scope',t['info']),panel('Schema',self.filter,t['schema']),(380,620)))
        self.input=QLabel('Choose a dataset in Datasets')
        self.input.setWordWrap(True)
        self.policy=QLabel()
        self.method.currentTextChanged.connect(self.policy_text)
        self.policy_text()
        add(panel('Input   /   Set in Datasets',self.input,line('First entry',self.start,'Events',self.count,'Block',self.block,None),
                  line(*self.groups,None)),panel('Encoding policy',line(self.method,'Tolerance %',self.tol,'q factor',self.factor,'|Δx|, |Δy|',self.slope),
                  self.policy,QLabel('Memory and concurrent job limits are in Settings. Selected ROOT fields include MET soft terms.')),
            line(self.dest,button('Output…',self.choose_dest),run('compress','Compress and verify')),
            panel('Complete candidates  /  Each includes framing',t['candidates']))
        self.dec=QLabel('No artifact decoded')
        self.dec.setWordWrap(True)
        add(line(self.art,button('Browse',self.choose_art),run('decode','Decode'),save('records','Export JSON')),
            self.dec,QLabel('Double-click an event to inspect particle ordinals and coordinates.'),t['records'])
        self.ver=QLabel('Verification not performed')
        self.ver.setWordWrap(True)
        self.ver.setWordWrap(True)
        add(line(run('canonical','Canonical'),run('external','External ATLAS'),save('verification','Export JSON'),None),
            QLabel('Uses Datasets source + Decompression file. Legacy bounds come from Compression.'),self.ver,
            split(panel('Verification coverage',t['verification']),panel('Maximum errors  /  Diagnostic estimates',t['metrics'])))
        self.obs=combo(['pt','eta','phi','mass','energy','pair','collection','diphoton','dilepton','fourlepton','dijet','deltaR','vector_pt'],'pair')
        self.view=combo(['Overlay','Difference','Absolute error','Relative error'])
        self.plot=Plot()
        self.obs.currentTextChanged.connect(self.redraw)
        self.view.currentTextChanged.connect(self.redraw)
        add(line(run('analysis','Analyze ATLAS'),self.obs,self.view,save('figure','PNG / SVG'),None),
            split(self.plot,panel('Event selections   /   pt ≥ 25 GeV · |η| ≥ 2.5 · ΔR < 0.4 · pair ≥ 90 GeV',t['migration']),(390,190),Qt.Vertical),
            QLabel('Vector pt is a selected-object diagnostic. Original MET terms are exported separately.'))
        self.history=combo(['Current session','Historical E2.2','Historical E2.3.3','Historical E2.3.5','Historical E2.4.1'])
        self.history.currentIndexChanged.connect(self.bench_view)
        self.chart=Plot()
        add(line(*self.options.values(),None),line('Warm-up + runs',self.reps,run('benchmark','Compare'),self.history,save('csv','Export CSV'),None),
            QLabel('First checked method is the baseline. Historical tables have distinct scopes and denominators.'),
            split(t['bench'],self.chart,(230,350),Qt.Vertical))
        self.logs=QPlainTextEdit()
        self.logs.setReadOnly(True)
        t['jobs'].currentCellChanged.connect(self.show_log)
        add(line(button('Cancel selected',self.cancel),None),split(t['jobs'],self.logs,(300,250),Qt.Vertical))
        form=QFormLayout()
        for k,x in self.paths.items():
            form.addRow(k.title()+' directory',line(x,button('Choose…',lambda w=x:self.directory(w))))
        for label,w in [('Backend',self.backend),('Theme',self.theme),('Concurrent workers',self.workers),('Persistent native threads',self.threads),('Memory target per worker (MiB)',self.mem),
                        ('Default method',self.default_method),('Default tolerance (%)',self.default_tol),('Histogram bins',self.bins)]:
            form.addRow(label,w)
        settings=QWidget()
        settings.setLayout(form)
        form.addRow(button('Save and apply defaults',self.settings,True))
        add(settings)
        self.theme.currentTextChanged.connect(self.style_app)
        self.queue.ready.connect(self.receive)
        self.queue.changed.connect(self.refresh)
        self.src.textChanged.connect(self.source_changed)
        self.art.textChanged.connect(self.art_changed)
        self.style_app()
        self.refresh()
        self.nav.setCurrentRow(0)

    def event_detail(self,i,j):
        dlg=QDialog(self)
        dlg.setWindowTitle('Event details  /  canonical q x y μ · selected pt η φ [m]')
        layout=QVBoxLayout(dlg)
        row=self.tables['records'].rows[i]
        grid=Grid()
        layout.addWidget(grid)
        counts=row.get('counts',[])
        names=[(name,k) for name,n in zip(GROUPS,counts) for k in range(n)]
        canonical=row.get('canonical') or []
        selected=row.get('selected_MeV') or []
        layout.insertWidget(0,QLabel(f"Entry {row['entry']}    Run {row.get('run','—')}    Event {row.get('event','—')}    Counts {counts}"))
        grid.fill([dict(collection=name,ordinal=k,source_coordinates_MeV=selected[n] if selected else '—',
                        canonical_GeV=canonical[n] if canonical else 'Lossless source')
                   for n,(name,k) in enumerate(names or [('Canonical',i) for i in range(len(canonical))])])
        dlg.resize(980,480)
        dlg.exec()

    def policy_text(self):
        key=list(METHODS)[self.method.currentIndex()]
        self.policy.setText('80001 prefix • all collections • strict signed subsets • native mass words' if key=='mxb1' else
                            'Lossless native words • ROOT only' if key in ('native','columns','shuffle') else
                            'ROOT only • native shuffle, PX5 scalar and fast • smallest verified file' if key=='auto' else
                            'Error-bounded lossy • exact canonical checks and source audit for ATLAS')

    def navigate(self,i):
        self.pages.setCurrentIndex(i)
        self.title.setText(PAGES[i])
        self.subtitle.setText(DESCRIPTIONS[i])

    def style_app(self):
        dark=self.theme.currentIndex()==1
        bg,card,fg,border,muted,sel=('#101a24','#192633','#e4ecf3','#354758','#a6bfcd','#18565c') if dark else ('#f1f5f8','white','#163143','#d3dfe6','#526978','#d2ebe9')
        self.setPalette(QApplication.palette())
        self.setStyleSheet(f"""
        QScrollArea > QWidget > QWidget {{background:{bg}}}
        QWidget {{color:{fg};font:10pt "Segoe UI";}}
        QMainWindow,QStackedWidget,QScrollArea {{background:{bg}}}
        QLabel#brand {{background:#102735;color:#effafa;font-size:15pt;font-weight:600;padding:15px}}
        QLabel#title {{font-size:20pt;font-weight:600}}
        QLabel#hint {{color:{muted}}}
        QListWidget#rail {{background:#132e3e;color:#cee1e9;border:none;padding-top:18px;outline:none}}
        QListWidget::item {{padding:14px 8px}}
        QListWidget::item:selected {{background:#106c6c;color:white;border-left:4px solid #56dac2}}
        QLineEdit,QComboBox,QSpinBox,QPushButton,QPlainTextEdit {{background:{card};border:1px solid {border};padding:7px;border-radius:4px}}
        QPushButton[primary=true] {{background:#08736e;color:white;border:1px solid #08736e;font-weight:600}}
        QPushButton:hover {{border:1px solid #11ae99}}
        QGroupBox {{background:{card};border:1px solid {border};border-radius:6px;margin-top:12px;padding:18px 6px 5px;font-weight:600}}
        QGroupBox::title {{subcontrol-origin:margin;left:12px;top:3px;background:{card};padding:2px 6px}}
        QTableWidget {{background:{card};alternate-background-color:{bg};border:1px solid {border};selection-background-color:{sel};selection-color:{fg}}}
        QHeaderView::section {{background:{bg};color:{muted};padding:7px;border:none;font-weight:600}}
        QProgressBar {{border:1px solid {border};text-align:center}}
        QProgressBar::chunk {{background:#179f90}}
        QSplitter::handle {{background:{border}}}
        """)
        for p in (self.chart,self.plot):
            p.style(dark)

    def directory(self,w):
        path=QFileDialog.getExistingDirectory(self,'Choose folder',w.text())
        if path:
            w.setText(path)

    def settings(self):
        prefs={k:w.text() for k,w in self.paths.items()}
        try:
            for value in prefs.values():
                if not Path(value).is_absolute():
                    raise ValueError('Use absolute directories')
                Path(value).mkdir(parents=True,exist_ok=True)
            prefs.update(threads=self.threads.value(),backend=self.backend.currentText(),theme=self.theme.currentText(),workers=self.workers.value(),memory=self.mem.value(),
                         method=self.default_method.currentText(),tol=self.default_tol.currentText(),bins=self.bins.value())
            self.prefs.write_text(json.dumps(prefs),encoding='utf8')
            self.method.setCurrentText(prefs['method'])
            self.tol.setCurrentText(prefs['tol'])
            self.dest.setText(str(Path(prefs['output'])/(Path(self.src.text()).stem+'.pcs')))
            self.redraw()
            self.notice.setText('Preferences saved')
        except Exception as exc:
            self.notice.setText(str(exc))

    def choose_source(self):
        name=QFileDialog.getOpenFileName(self,'Open local source')[0]
        if name:
            self.src.setText(name)
            self.submit('inspect')

    def choose_art(self):
        name=QFileDialog.getOpenFileName(self,'Compressed file')[0]
        if name:
            self.art.setText(name)

    def choose_dest(self):
        name=QFileDialog.getSaveFileName(self,'New file',self.dest.text(),'Studio (*.pcs)')[0]
        if name:
            self.dest.setText(name)

    def download(self):
        if QMessageBox.question(self,'CERN Open Data','Download the first verified 80001 file (55,200,147 bytes) to the cache?')==QMessageBox.Yes:
            self.submit('download')

    def dragEnterEvent(self,e):
        if e.mimeData().hasUrls() and e.mimeData().urls()[0].isLocalFile():
            e.acceptProposedAction()

    def dropEvent(self,e):
        self.nav.setCurrentRow(1)
        self.src.setText(e.mimeData().urls()[0].toLocalFile())
        self.submit('inspect')

    def source_changed(self):
        self.data.clear()
        self.art.clear()
        self.art_changed()
        self.input.setText(self.src.text())
        self.dest.setText(str(Path(self.paths['output'].text())/(Path(self.src.text()).stem+'.pcs')))
        for key in ('schema','info','bench','candidates'):
            self.tables[key].fill([])
        self.bench_view()

    def art_changed(self):
        for key in ('analysis','decode','external','canonical','compress'):
            self.data.pop(key,None)
        for key in ('records','verification','metrics','migration','cost','session'):
            self.tables[key].fill([])
        self.dec.setText(self.art.text())
        self.ver.setText('Verification not performed')
        self.report.setText('No verified artifact selected')
        self.latest={}
        self.redraw()

    def filter_schema(self):
        for i,r in enumerate(self.tables['schema'].rows):
            self.tables['schema'].setRowHidden(i,self.filter.text().lower() not in str(r).lower())

    def request(self,mode):
        scope=Scope(self.start.value(),self.count.value(),''.join(str(int(x.isChecked())) for x in self.groups),
                    self.block.value(),self.tol.currentText(),self.factor.text(),self.slope.text())
        paths={k:w.text() for k,w in self.paths.items()}
        for v in paths.values():
            Path(v).mkdir(parents=True,exist_ok=True)
        return dict(threads=self.threads.value(),backend=self.backend.currentIndex(),mode=mode,source=self.src.text(),artifact=self.dest.text() if mode=='compress' else self.art.text(),
                    scope=asdict(scope),workers=self.workers.value(),memory=self.mem.value(),method=list(METHODS)[self.method.currentIndex()],
                    methods=[k for k,x in self.options.items() if x.isChecked()],reps=self.reps.value(),**paths)

    def submit(self,mode):
        try:
            req=self.request(mode)
            if mode=='compress' and Path(req['artifact']).exists():
                raise ValueError('Output already exists. Choose a new file.')
            if mode in ('external','canonical','analysis'):
                saved=self.data.get('compress')
                self.art_changed()
                if saved:
                    self.data['compress']=saved
                self.ver.setText('Verification pending')
            self.queue.enqueue(req)
        except Exception as exc:
            self.notice.setText(str(exc))

    def receive(self,j,r):
        req=j['req']
        mode=req['mode']
        t=self.tables
        if mode=='download':
            self.src.setText(r['source'])
            mode='inspect'
        elif req['source']!=self.src.text() or (mode in ('decode','analysis','external','canonical') and req['artifact']!=self.art.text()):
            return
        if mode=='inspect':
            if 'records' in r:
                self.art.setText(r['source'])
                self.data['decode']=r
            if self.src.text()!=r['source']:
                self.src.setText(r['source'])
            self.count.setValue(min(self.count.value(),r.get('entries',1000)))
            t['info'].pairs(summary(r))
            t['schema'].fill([dict(Tree=k,Entries=v['entries'],Branch=name,Type=typ)
                             for k,v in r.get('trees',{}).items() for name,typ in v['types'].items()])
            self.filter_schema()
            self.input.setText(r['source']+'   •   '+r['format'])
            self.report.setText(self.input.text())
            t['session'].pairs(summary(r))
        elif mode=='benchmark':
            self.data[mode]=r
            self.history.setCurrentIndex(0)
            self.bench_view()
        else:
            if mode=='compress':
                self.art_changed()
                self.art.setText(r['artifact'])
                t['candidates'].fill(self.table_rows(r))
            self.dec.setText(f"{r['format']}   /   {r['representation']}   /   {r['events']} events   /   {r['objects']} objects   /   collections {r.get('collection_counts') or '—'}\n{r['scope']}")
            if r['records']:
                t['records'].fill(r['records'])
            if mode!='decode':
                self.ver.setText(f"{r.get('backend','Python reference')}   •   {r['status']}   •   {r['physical']} physical   /   {r['lossless']} lossless (no physical certification)   /   {r['pairs']} checked pairs")
                t['verification'].pairs({k:r[k] for k in ('status','physical','lossless','unsupported','pairs','events','objects','scope','artifact_sha256')})
                if 'coverage' in r:
                    c=r['coverage']
                    self.ver.setText(f"{r['backend']}   •   {r['status']}   •   {r['pairs']} pairs\n"
                        f"Universal causal {c['causal']}    Signed {c['signed']}    Absolute only {c['absolute']}    "
                        f"Selected only {c['selected']}    Undefined {c['undefined']}    Whole lossless {c['whole']}")
                    t['verification'].pairs(dict(events=r['events'],objects=r['objects'],**c))
                t['metrics'].pairs(r['errors'])
                self.latest=r
                self.report.setText(Path(req['source']).name+'   /   '+self.ver.text())
                self.report.setToolTip(req['source'])
                stats={k:r[k] for k in ('method','representation','events','objects','original','bytes','physical','lossless','scope')}
                stats.update(backend=r.get('backend','Python reference'),tolerance_pct=r['scope']['tol'],ratio=r['original']/r['bytes'],collections=', '.join(g for g,v in zip(GROUPS,r['scope']['groups']) if v=='1') if r['source_hash'] and 'PCS1' in r['format'] and r['format'].split()[-1] in METHODS else 'See source scope')
                for key in ('native_seconds','python_and_io_seconds','exchange_seconds','events_s','peak_MiB','encode_s'):
                    if key in r or key in self.data.get('compress',{}):
                        stats[key]=r.get(key,self.data.get('compress',{}).get(key))
                t['session'].pairs(stats)
                t['cost'].pairs(r['accounting'])
            if mode=='analysis':
                t['migration'].fill([dict(selection=k,**{x:v.get(x,0) for x in ('both','neither','into','out','undefined')}) for k,v in r['migration'].items()])
        self.data[mode]=r
        self.redraw()

    def table_rows(self,r):
        return [{k:x[k] for k in ('method','bytes','original','ratio','bits_object','saving_pct','encode_s','decode_s','verify_s','events_s','peak_MiB','lossless','physical')} for x in r['table']]

    def bench_view(self):
        ax=self.chart.ax
        ax.clear()
        if self.history.currentIndex():
            with (RES/(self.history.currentText().split()[-1]+'.csv')).open(encoding='utf8') as f:
                rows=list(csv.DictReader(f))
            ax.set_title('Historical table only • see original study for definitions')
        else:
            rows=self.table_rows(self.data.get('benchmark',{'table':[]}))
            if rows:
                bars=ax.bar([x['method'] for x in rows],[x['bytes'] for x in rows],color='#10988b',width=.55)
                ax.bar_label(bars,padding=3,color='#7997a6')
                ax.set_ylim(0,1.18*max(x['bytes'] for x in rows))
                ax.set_ylabel('Complete bytes')
        self.tables['bench'].fill(rows)
        self.chart.style(self.theme.currentIndex()==1)

    def redraw(self):
        key=self.obs.currentText()
        self.plot.hist(self.data.get('analysis',{}).get('series',{}).get(key,[]),key,self.view.currentText(),self.bins.value())

    def refresh(self):
        jobs=self.queue.jobs
        if not jobs:
            return
        table=self.tables['jobs']
        old=table.currentRow()
        table.fill([dict(Job=j['req']['mode'],State=j['state'],Backend=j.get('backend',BACKENDS[j['req'].get('backend',0)]),Seconds=j.get('elapsed',''),Start=j.get('start',''),
                         Finish=j.get('finish',''),Output=j.get('output','')) for j in jobs])
        if old<0 or getattr(self,'num_jobs',0)<len(jobs):
            table.selectRow(len(jobs)-1)
        self.num_jobs=len(jobs)
        self.show_log()
        j=next((x for x in jobs if x['state']=='Running'),jobs[-1])
        i,n,msg=j['log'][-1] if j['log'] else (0,1,'')
        active=j['state']=='Running'
        self.progress.setRange(0,n if active else 1)
        self.progress.setValue(i if active else int(j['state']=='Completed'))
        self.notice.setText(f"{j['req']['mode']}   •   {j['state']}   {msg if active else j.get('error','').strip().split(chr(10))[-1][:90]}")
        if j['state'] in ('Failed','Cancelled') and j['req']['mode'] in ('external','canonical','analysis') and not self.latest:
            self.ver.setText('Verification '+j['state'].lower()+' • see Jobs and Logs')

    def show_log(self):
        i=self.tables['jobs'].currentRow()
        if i>=0:
            self.logs.setPlainText(json.dumps(self.queue.jobs[i],indent=2))

    def cancel(self):
        i=self.tables['jobs'].currentRow()
        if i>=0:
            self.queue.cancel(self.queue.jobs[i])

    def save_dialog(self,kind):
        suffix={'csv':'csv','figure':'png','report':'md'}.get(kind,'json')
        path=QFileDialog.getSaveFileName(self,'Export',str(Path(self.paths['output'].text())/(kind+'.'+suffix)),
                                         'PNG (*.png);;SVG (*.svg)' if kind=='figure' else f'{suffix} (*.{suffix})')[0]
        if path:
            try:
                self.write(kind,Path(path))
                self.notice.setText('Saved '+path)
            except Exception as exc:
                self.notice.setText(str(exc))

    def write(self,kind,path):
        if path.resolve() in [Path(x.text()).resolve() for x in (self.src,self.art)]:
            raise ValueError('Choose a separate export path')
        if kind=='figure':
            if not self.data.get('analysis'):
                raise ValueError('Analyze first')
            self.plot.figure.savefig(path,dpi=160)
            return
        if kind=='csv':
            if not self.tables['bench'].rows:
                raise ValueError('No benchmark rows')
            self.tables['bench'].write(path)
            return
        if kind=='records':
            r=next((self.data[k] for k in ('decode','analysis','external','canonical') if k in self.data),{})
            if not r:
                raise ValueError('Decode first')
            obj=dict(version=VERSION,scope=r['scope'],records=r['records'],collections=GROUPS,source=r['source_hash'])
        elif kind=='manifest':
            obj=self.data['inspect']
        else:
            if not self.latest:
                failed=next((j for j in reversed(self.queue.jobs) if j['req']['mode'] in ('canonical','external','analysis')
                             and j['req']['artifact']==self.art.text() and j['req']['source']==self.src.text()
                             and j['state'] in ('Failed','Cancelled')),None)
                if kind=='verification' and failed:
                    path.write_text(json.dumps(dict(version=VERSION,verification='Not certified',job=failed),indent=2),encoding='utf8')
                    return
                raise ValueError('No completed verification for this file')
            obj=dict(version=VERSION,observed=summary(self.latest),session={k:summary(r) for k,r in self.data.items() if k in ('compress','benchmark','analysis')},
                     benchmarks=self.data.get('benchmark',{}).get('table',[]))
        text=json.dumps(obj,indent=2)
        if kind=='report':
            text='# PhysCompress Studio '+VERSION+' | Current session\n\nObserved measurements follow. Exact pair and coordinate constraints apply to checked canonical events only. Source-relative coverage requires the external audit. Lossless fallback carries no physical certificate. Failed jobs are recorded separately. Historical comparisons excluded.\n\n```json\n'+text+'\n```\n'
            r=self.latest
            lines=['## Observed results','',f"File  {r['artifact']}",'',f"Method  {r['method']} · {r['representation']} · tolerance {r['scope']['tol']}%",'',
                   'Measure | Value','---|---',f"Events | {r['events']}",f"Objects | {r['objects']}",f"Selected input bytes | {r['original']}",
                   f"Complete bytes | {r['bytes']}",f"Verification | {r['status']}",f"Physical checks | {r['physical']} events",
                   f"Whole lossless | {r['lossless']} events",f"Checked pairs | {r['pairs']}",'', '## Configuration and audit details','']
            text=text.replace('```json','\n'.join(lines)+'\n```json')
        path.write_text(text,encoding='utf8')

    def closeEvent(self,e):
        if self.queue.running:
            for j in reversed(self.queue.jobs):
                self.queue.cancel(j)
            self.notice.setText('Stopping workers. Close again after cleanup.')
            e.ignore()
        else:
            e.accept()
