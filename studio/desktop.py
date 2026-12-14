"""Release workstation. Keep historical Studio widgets and test fixtures usable."""
from .ui import *
from .release_engine import DEMO,catalog,MODES
from PySide6.QtCore import QUrl,QTimer
from PySide6.QtGui import QDesktopServices,QShortcut,QKeySequence
import os,html,uuid,shutil

RELEASE="1.0.0-rc.1"
PROFILES={"strict":"Physics certified   /   MXB1 signed strict","rows":"Lossless   /   Native rows",
          "shuffle":"Lossless   /   Byte shuffle","px_fast":"Canonical JSON   /   PX5 fast",
          "px_scalar":"Canonical JSON   /   PX5 scalar","v4_scalar":"Canonical JSON   /   PHYC v4 scalar",
          "v4_geo":"Canonical JSON   /   PHYC v4 geometric"}
INTRO="""<h2>Compress selected scientific records</h2>
<p>Inspect a compatible ATLAS PHYSLITE file or open the synthetic example below. Canonical GeV JSON uses the separate PX5 / PHYC choices.</p>
<p><b>Lossless</b> keeps selected words exactly. <b>Strict</b> requires a supported source policy. Its default 1% bound applies to certified invariants. Analysis cuts can change.</p>
<p>These files contain selected objects, identities and soft MET. Other branches and ROOT structure are excluded. Keep the original for independent verification.</p>
<p>Try the demo, choose Compression, then Compress and verify. Open Overview for measured savings or Decompression to inspect the output.</p>"""


class Desktop(Window):
    def __init__(self,home):
        self.extra=home/"release.json"
        self.batch=[]
        self.pending={}
        self.summary_result={}
        super().__init__(home)
        self.setWindowTitle("PhysCompress Studio   /   "+RELEASE)
        self.menuWidget().setText("   PhysCompress    /    STUDIO                                     1.0.0   RC 1")
        self.nav.setFixedWidth(216)
        self.nav.addItem("10    Help and About")
        self.pages.addWidget(QWidget())
        def page(i,*items):
            widget=QWidget()
            layout=QVBoxLayout(widget)
            layout.setContentsMargins(4,4,4,4)
            for item in items:
                layout.addWidget(item,int(isinstance(item,(Grid,QSplitter,Plot,QTextBrowser))))
            scroll=QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setWidget(widget)
            old=self.pages.widget(i)
            self.pages.removeWidget(old)
            self.pages.insertWidget(i,scroll)
            old.deleteLater()
        def act(mode,label):
            self.actions[mode]=button(label,lambda:self.submit(mode),True)
            return self.actions[mode]
        def save(kind,label):
            return button(label,lambda:self.save_dialog(kind))
        self.method=combo(PROFILES.values())
        self.method.currentIndexChanged.connect(self.profile_changed)
        self.default_method=combo(PROFILES.values())
        self.length=spin(1,100000000,96)
        self.all_events=QCheckBox("All remaining events")
        self.all_events.toggled.connect(self.length.setDisabled)
        self.window_size=spin(1,1000,1000)
        self.cache_limit=spin(1,64,12)
        self.reserve=spin(1,128,12)
        self.level=combo(["Summary","Detailed"])
        self.before=Plot()
        self.before.setMaximumHeight(195)
        self.theme.currentTextChanged.connect(lambda:self.before.style(self.theme.currentIndex()==1))
        self.picker=QComboBox()
        self.picker.currentIndexChanged.connect(self.pick)
        self.policy=QLabel()
        self.policy.setWordWrap(True)
        self.method.currentTextChanged.connect(self.policy_text)
        self.scope_note=QLabel()
        for cb in self.groups:
            cb.toggled.connect(self.scope_text)
        self.scope_text()
        t=self.tables
        self.report.setText("Start with the offline example or inspect a local dataset.")
        page(0,line(button("Open dataset",self.choose_source),button("Try offline demo",self.demo,True),None,
                    *[save(k,k.upper()) for k in ("json","summary","html")]),self.report,self.before,
             split(panel("Current job",t["session"]),panel("Measured size   /   selected records",t["cost"])))
        page(1,line(self.src,button("Add files",self.choose_source),button("Add folder",self.folder),act("inspect","Inspect")),
             line(self.picker,button("Remove",self.remove),button("CERN catalog",self.browser),save("manifest","Manifest")),
             split(panel("Source compatibility",t["info"]),panel("Trees and branches",self.filter,t["schema"])))
        self.src.textChanged.connect(self.clear_summary)
        self.art.textChanged.connect(self.clear_summary)
        page(2,panel("Scope   /   zero-based entries",self.input,line("Start",self.start,"Count",self.length,self.all_events,None),
                     line(*self.groups,None),self.scope_note),
             panel("Storage policy",line(self.method,"Tolerance %",self.tol,None),self.policy),
             line(self.dest,button("Save as",self.choose_dest),act("compress","Compress and verify")),
             line(button("Queue all listed sources",self.enqueue_all),QLabel("Batch files use the output folder in Settings."),None),t["candidates"])
        page(3,line(self.art,button("Open",self.choose_art),act("decode","Decode and check")),
             line(button("Selected JSON",lambda:self.export_data("json")),button("Selected ROOT",lambda:self.export_data("root")),None),
             self.dec,QLabel("MW42 preview shows up to 100 events. Export streams the full selection."),t["records"])
        page(4,line(button("Check integrity",lambda:self.submit("decode")),act("external","Audit against source"),
                    button("Legacy canonical",lambda:self.submit("canonical")),save("verification","Verification JSON")),
             QLabel("Uses Datasets + Decompression. Integrity alone cannot certify physical error. No standalone source certificate."),
             self.ver,split(t["verification"],t["metrics"]))
        self.obs.addItems(["pair_M2","collection_M2"])
        self.obs.removeItem(self.obs.findText("vector_pt"))
        page(5,line(act("analysis","Analyze"),self.obs,self.view,save("figure","PNG / SVG"),save("points","Chart CSV")),
             split(self.plot,t["migration"],(360,170),Qt.Vertical),
             QLabel("Event cuts: pT 25 GeV, |eta| 2.5, delta R 0.4, mass 90 GeV. Selection can change. Strict analysis limit 1,000 events."))
        page(6,line(act("benchmark","Run matched comparison"),self.history,save("csv","CSV"),None),
             QLabel("Current ROOT selection: native rows, shuffle and strict when admitted. One verified run each."),
             QLabel("Athena, SZ3, ZFP, QPET and native ROOT benchmarks unavailable in this Windows build. Historical rows use earlier scopes."),
             split(t["bench"],self.chart,(215,310),Qt.Vertical))
        page(7,line(button("Cancel selected",self.cancel),button("Retry / resume",self.retry),
             button("Open output folder",self.open_output),button("Load result",self.load_result),None),split(t["jobs"],self.logs,(300,250),Qt.Vertical))
        self.form=QFormLayout()
        for k,x in self.paths.items():
            self.form.addRow(k.title()+" directory",line(x,button("Choose",lambda w=x:self.directory(w))))
        for name,w in [("Default profile",self.default_method),("Default tolerance %",self.default_tol),("Window events",self.window_size),
                       ("Concurrent jobs",self.workers),("Native threads per job",self.threads),("Sampled guard per process (MiB)",self.mem),
                       ("Cache limit (GiB)",self.cache_limit),("Free reserve (GiB)",self.reserve),("Histogram bins",self.bins),
                       ("Theme",self.theme),("Logging",self.level)]:
            self.form.addRow(name,w)
        self.form.addRow(line(button("Save preferences",self.settings,True),button("Restore defaults",lambda:self.configure({})),None))
        box=QWidget()
        box.setLayout(self.form)
        page(8,box)
        helptext=QTextBrowser()
        helptext.setHtml(INTRO+"<h3>PhysCompress Studio "+RELEASE+"</h3><p>Independent research software. No ATLAS affiliation or production superiority claim. Ctrl+O opens files. F1 opens this page.</p>")
        page(9,helptext,line(button("Try offline demo",self.demo,True),button("English manual",lambda:self.manual("USER_MANUAL")),
                     button("Russian quick start",lambda:self.manual("QUICK_START_RU")),None))
        self.configure(json.loads(self.extra.read_bytes()) if self.extra.exists() else {})
        self.policy_text()
        self.ver.setWordWrap(True)
        self.dec.setWordWrap(True)
        self.nav.setCurrentRow(0)
        self.navigate(0)
        self.resize(1320,870)
        for key,func in [("Ctrl+O",self.choose_source),("F1",lambda:self.nav.setCurrentRow(9))]:
            QShortcut(QKeySequence(key),self,activated=func)
        if not (home/"welcome").exists():
            self.nav.setCurrentRow(9)
            (home/"welcome").touch()

    def navigate(self,i):
        if i==9:
            self.pages.setCurrentIndex(i)
            self.title.setText("Help and About")
            self.subtitle.setText("Local workflows   /   Scientific scope")
        else:
            super().navigate(i)

    def configure(self,p):
        for k,w in self.paths.items():
            w.setText(p.get(k,str(self.home/k)))
        for k,w,v in self.numbers():
            w.setValue(p.get(k,v))
        self.theme.setCurrentText(p.get("theme","Dark"))
        self.level.setCurrentText(p.get("level","Summary"))
        self.default_tol.setCurrentText(p.get("tol","1"))
        self.default_method.setCurrentText(p.get("method",PROFILES["strict"]))
        self.method.setCurrentText(self.default_method.currentText())
        self.tol.setCurrentText(self.default_tol.currentText())
        self.before.style(self.theme.currentIndex()==1)

    def numbers(self):
        return [("workers",self.workers,1),("threads",self.threads,4),("memory",self.mem,1536),
                ("window",self.window_size,1000),("reserve",self.reserve,12),("cache_limit",self.cache_limit,12),("bins",self.bins,35)]

    def config(self):
        p={k:w.text() for k,w in self.paths.items()}
        for v in p.values():
            if not Path(v).is_absolute():
                raise ValueError("Absolute directories required")
            Path(v).mkdir(parents=True,exist_ok=True)
        p.update({k:w.value() for k,w,_ in self.numbers()})
        if p["workers"]*p["threads"]>8 or p["workers"]*p["memory"]>6144:
            raise ValueError("Use at most 8 total threads and 6144 MiB combined worker targets")
        return dict(p,level=self.level.currentText(),theme=self.theme.currentText(),
                    method=self.default_method.currentText(),tol=self.default_tol.currentText())

    def settings(self):
        try:
            p=self.config()
            tmp=self.extra.with_suffix(".tmp")
            tmp.write_text(json.dumps(p))
            tmp.replace(self.extra)
            self.configure(p)
            self.source_changed()
            self.notice.setText("Preferences saved")
        except Exception as e:
            self.notice.setText(str(e))

    def manual(self,name):
        dlg=QDialog(self)
        dlg.resize(880,680)
        text=QTextBrowser()
        text.setMarkdown((RES/("E4_"+name+".md")).read_text(encoding="utf-8-sig"))
        QVBoxLayout(dlg).addWidget(text)
        dlg.exec()

    def profile_changed(self,i):
        if self.dest.text() and Path(self.dest.text()).suffix in (".mw",".pcs"):
            self.dest.setText(str(Path(self.dest.text()).with_suffix(".mw" if i<3 else ".pcs")))

    def policy_text(self):
        if self.method.count()!=len(PROFILES):
            return super().policy_text()
        k=list(PROFILES)[self.method.currentIndex()]
        self.tol.setEnabled(k not in ("rows","shuffle"))
        self.policy.setText("Strict requires a verified source policy. Invariant bounds do not guarantee unchanged selections."
            if k=="strict" else "Exact selected Float32 words. No physical certificate." if k in MODES else
            "Canonical GeV JSON only. Explicit range up to 1,000 events. ROOT collection choices do not apply.")

    def scope_text(self):
        excluded=[k for k,c in zip(GROUPS,self.groups) if not c.isChecked()]
        self.scope_note.setText("Includes IDs and soft MET. Excludes other branches and unselected entries."+(" Omitted: "+", ".join(excluded) if excluded else ""))

    def clear_summary(self):
        self.summary_result={}
        self.before.ax.clear()
        self.before.draw_idle()

    def demo(self):
        self.length.setValue(96)
        self.start.setValue(0)
        self.method.setCurrentIndex(0)
        self.all_events.setChecked(False)
        for group in self.groups:
            group.setChecked(True)
        self.tol.setCurrentText("1")
        self.add_files([str(DEMO)])
        self.dest.setText(str(Path(self.paths["output"].text())/("synthetic-"+uuid.uuid4().hex[:8]+".mw")))

    def pick(self,i):
        if 0<=i<len(self.batch):
            self.src.setText(self.batch[i])

    def remove(self):
        i=self.picker.currentIndex()
        if i>=0:
            self.batch.pop(i)
            self.picker.removeItem(i)
            if not self.batch:
                self.src.clear()
            self.pick(self.picker.currentIndex())

    def add_files(self,files):
        if not files:
            return
        for f in files:
            if f not in self.batch:
                self.batch.append(f)
                self.picker.addItem(Path(f).name,f)
        self.picker.setCurrentIndex(self.batch.index(files[0]))
        self.src.setText(files[0])
        self.nav.setCurrentRow(1)
        self.submit("inspect")

    def choose_source(self):
        self.add_files(QFileDialog.getOpenFileNames(self,"Add sources")[0])

    def folder(self):
        p=QFileDialog.getExistingDirectory(self,"Source directory")
        if p:
            self.add_files([str(x) for x in sorted(Path(p).iterdir()) if x.is_file() and x.suffix.lower() in (".root",".json")])

    def dropEvent(self,e):
        self.add_files([u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile()])
        e.acceptProposedAction()

    def source_changed(self):
        super().source_changed()
        self.dest.setText(str(Path(self.paths["output"].text())/(Path(self.src.text()).stem+".mw")))
        self.profile_changed(self.method.currentIndex())

    def choose_dest(self):
        path=QFileDialog.getSaveFileName(self,"New output",self.dest.text())[0]
        if path:
            self.dest.setText(path)

    def request(self,mode):
        r=self.config()
        scope=Scope(start=self.start.value(),count=min(self.length.value(),1000),tol=self.tol.currentText(),
                    groups="".join(str(int(x.isChecked())) for x in self.groups))
        kind=list(PROFILES)[self.method.currentIndex()]
        r.update(mode=mode,source=self.src.text(),artifact=self.dest.text() if mode=="compress" else self.art.text(),
            scope=asdict(scope),backend=0,method=kind,methods=["px_fast","px_scalar"],reps=1,
            length=self.length.value(),all=self.all_events.isChecked(),release=True)
        return r

    def enqueue_all(self):
        try:
            if not self.batch:
                raise ValueError("Add sources in Datasets first")
            r=self.request("compress")
            for i,p in enumerate(self.batch):
                dest=Path(r["output"])/(str(i+1)+"-"+Path(p).stem+(".mw" if r["method"] in MODES else ".pcs"))
                self.queue.enqueue(dict(r,source=p,artifact=str(dest)))
            self.nav.setCurrentRow(7)
        except Exception as exc:
            self.notice.setText(str(exc))

    def retry(self):
        i=self.tables["jobs"].currentRow()
        if i>=0 and self.queue.jobs[i]["state"] in ("Failed","Cancelled","Interrupted"):
            self.queue.enqueue(self.queue.jobs[i]["req"])

    def open_output(self):
        i=self.tables["jobs"].currentRow()
        if i>=0 and self.queue.jobs[i].get("output"):
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(self.queue.jobs[i]["output"]).parent)))

    def load_result(self):
        i=self.tables["jobs"].currentRow()
        if i>=0:
            job=self.queue.jobs[i]
            if job.get("measurement"):
                self.src.setText(job["req"]["source"])
                self.receive(job,job["measurement"])
                self.nav.setCurrentRow(0)
            else:
                self.notice.setText("Select a completed compression job")

    def export_data(self,ext):
        if not self.data.get("decode"):
            self.notice.setText("Decode the container first")
            return
        if self.data["decode"]["format"]!="MW42 v1":
            if ext=="json":
                return self.save_dialog("records")
            self.notice.setText("Legacy exports support JSON only")
            return
        path=QFileDialog.getSaveFileName(self,"Export selection","selected."+ext)[0]
        if path:
            self.queue.enqueue(dict(self.request("export"),destination=path))

    def submit(self,mode):
        if mode=="decode":
            self.art_changed()
        super().submit(mode)

    def redraw(self):
        super().redraw()
        if self.obs.currentText().endswith("_M2") and self.view.currentText()!="Relative error":
            self.plot.ax.set_xlabel(self.obs.currentText()+" (GeV squared)")
            self.plot.draw_idle()

    def table_rows(self,r):
        keys=("method","bytes","raw_bytes","ratio","reduction_pct","saving_pct","encode_s","verify_s","elapsed_s","peak_MiB","physical")
        return [{k:x.get(k,"Not measured") for k in keys} for x in r["table"]]

    def receive(self,j,r):
        mode=j["req"]["mode"]
        if mode=="fetch":
            return self.add_files([r["source"]])
        if mode=="export":
            self.notice.setText("Export verified")
            return
        if mode=="inspect":
            if j["req"]["source"]!=self.src.text():
                return
            self.data["inspect"]=r
            t=self.tables
            self.input.setText(r["source"]+"   /   "+r.get("status",r["format"]))
            t["info"].pairs(summary(r))
            t["schema"].fill([dict(Tree=k,Entries=v["entries"],Branch=name,Type=typ)
                for k,v in r.get("trees",{}).items() for name,typ in v["types"].items()])
            self.filter_schema()
            if r.get("entries"):
                self.length.setValue(min(self.length.value(),r["entries"]))
            return
        if mode=="benchmark":
            return super().receive(j,r)
        if mode=="compress" and "raw_bytes" not in r:
            self.art.setText(r["artifact"])
            self.report.setText("Legacy JSON output / "+str(r["bytes"])+" bytes. Raw MW42 comparison unavailable.")
            self.tables["session"].pairs(summary(r))
            self.latest=r
            self.data[mode]=r
            return
        if mode in ("external","analysis","canonical") and j["req"]["source"]!=self.src.text():
            return
        if mode!="compress" and j["req"]["artifact"]!=self.art.text():
            return
        if mode=="compress":
            if j["req"]["source"]!=self.src.text():
                return
            self.art.setText(r["artifact"])
            self.tables["candidates"].fill(self.table_rows(dict(table=[r])))
            self.summary_result=r
            self.report.setText(f'{r["events"]:,} events    /    {r["objects"]:,} objects    /    {r["saved_bytes"]:,} bytes saved    /    {r["reduction_pct"]:.3f}% reduction    /    {r["ratio"]:.4f} x')
            self.tables["session"].pairs({k:v for k,v in summary(r).items() if k not in ("accounting","coverage","errors","native_reports")})
            self.tables["session"].setToolTip("Peak memory is a process measurement, not an operating system quota.")
            self.tables["cost"].fill([dict(metric=k,bytes=v,MB=v/1e6,GB=v/1e9,MiB=v/2**20,GiB=v/2**30)
                for k,v in r["accounting"].items() if k.endswith("bytes")])
            ax=self.before.ax
            ax.clear()
            ax.barh(["Output","Raw selection"],[r["bytes"],r["raw_bytes"]],color=["#13ab9b","#7091c9"])
            ax.set_xlabel("Complete bytes")
            self.before.style(self.theme.currentIndex()==1)
            self.nav.setCurrentRow(0)
        if mode=="decode":
            self.dec.setText(f'{r["format"]}   /   {r["events"]:,} events   /   {r["objects"]:,} objects   /   {r["status"]}')
            self.tables["records"].fill(r["records"])
            self.ver.setText("Decoded and checked structure. Source-relative verification requires original records.")
            self.tables["verification"].pairs(r.get("header",{"format":r["format"]}))
        else:
            self.latest=r
            self.ver.setText(f'{r["status"]}   /   {r["physical"]:,} physically checked events   /   {r["pairs"]:,} checked pairs')
            self.tables["verification"].pairs(dict(r.get("coverage",{}),undefined_observables=r.get("undefined",{}),
                source=r["source_hash"],events=r["events"],objects=r["objects"],status=r["status"]))
            self.tables["metrics"].pairs(r["errors"])
            if mode=="analysis":
                self.tables["migration"].fill([dict(selection=k,**{x:v.get(x,0) for x in ("both","neither","into","out","undefined")}) for k,v in r["migration"].items()])
        self.data[mode]=r
        self.redraw()

    def save_dialog(self,kind):
        ext={"summary":"csv","points":"csv","figure":"png","manifest":"json","records":"json","verification":"json"}.get(kind,kind)
        name=QFileDialog.getSaveFileName(self,"Export",kind+"."+ext,"PNG (*.png);;SVG (*.svg)" if kind=="figure" else "Files (*."+ext+")")[0]
        if name:
            try:
                path=Path(name)
                with tempfile.TemporaryDirectory(dir=path.parent) as d:
                    tmp=Path(d)/path.name
                    self.write(kind,tmp)
                    os.link(tmp,path)
                self.notice.setText("Saved "+name)
            except Exception as exc:
                self.notice.setText(str(exc))

    def write(self,kind,path):
        if kind=="points":
            key=self.obs.currentText()
            vals=self.data.get("analysis",{}).get("series",{}).get(key)
            if not vals:
                raise ValueError("Analyze this quantity first")
            with path.open("x",newline="") as f:
                writer=csv.writer(f)
                writer.writerow([key+"_source","decoded","residual","absolute","relative"])
                for x,y in vals:
                    d=math.remainder(y-x,math.tau) if key=="phi" else y-x
                    writer.writerow([x,y,d,abs(d),abs(d/x) if x else ""])
        elif kind in ("html","summary","json"):
            r=self.summary_result
            if not r:
                raise ValueError("Load a completed compression job")
            if kind=="summary":
                with path.open("x",encoding="utf8",newline="") as f:
                    csv.writer(f).writerows(r.items())
            elif kind=="html":
                rows="".join("<tr><th>"+html.escape(k)+"</th><td>"+html.escape(str(v))+"</td></tr>" for k,v in r.items())
                path.write_text('<meta charset=utf-8><style>body{font:16px system-ui;margin:4%}th,td{padding:8px;border-bottom:1px solid #aaa;text-align:left;overflow-wrap:anywhere}</style><h1>PhysCompress Studio</h1><p>Selected records only. Reduction uses complete raw selection bytes. Selection decisions can change.</p><table>'+rows+'</table>',encoding="utf8")
            else:
                path.write_text(json.dumps(r,indent=2),encoding="utf8")
        else:
            super().write(kind,path)

    def browser(self):
        dlg=QDialog(self)
        dlg.setWindowTitle("CERN Open Data   /   80000 (2015) and 80001 (2016) PHYSLITE")
        dlg.resize(1080,560)
        layout=QVBoxLayout(dlg)
        search=QLineEdit()
        search.setPlaceholderText("Filter 55,620 indexed files by run or UUID. First 100 matches shown.")
        table=Grid()
        items=catalog()
        def update():
            import itertools
            q=search.text().strip().lower()
            table.fill(list(itertools.islice((dict(uuid=k,record=v[0],run=v[1].split("_")[3],bytes=v[2],xrootd=v[4])
                         for k,v in items.items() if q in k or q in v[1].lower()),100)))
        search.textChanged.connect(update)
        update()
        def fetch():
            if table.currentRow()<0:
                return
            row=table.rows[table.currentRow()]
            dest=Path(self.paths["cache"].text())/(row["uuid"]+".root")
            if QMessageBox.question(dlg,"Confirm HTTPS transfer",f'{row["bytes"]:,} bytes plus {self.reserve.value()} GiB reserve. Save to {dest}?')==QMessageBox.Yes:
                self.queue.enqueue(dict(self.request("fetch"),catalog=row["uuid"]))
                dlg.accept()
        for w in [search,table,QLabel("Policy eligibility requires local schema, provenance and integrity checks. XRootD URIs are for optional external clients."),
                  line(button("Download HTTPS",fetch),button("Open cache",lambda:QDesktopServices.openUrl(QUrl.fromLocalFile(self.config()["cache"]))),None)]:
            layout.addWidget(w)
        dlg.exec()
