"""Exercise real controls. The last two arguments specify input and a fresh output folder."""
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
import json,traceback

def demo(w,source,out):
    out.mkdir(exist_ok=True,parents=True)
    shots=out/'screenshots'
    shots.mkdir(exist_ok=True)
    w.resize(1380,920)
    import os
    if os.environ.get('PHYS_DEMO_HYBRID')=='1':
        w.backend.setCurrentIndex(3 if os.environ.get('PHYS_DEMO_STREAM') else 2)
    mixed=os.environ.get('PHYS_DEMO_MXB')=='1'
    if mixed:
        w.method.setCurrentIndex(w.method.count()-1)
        w.threads.setValue(4)
    w.src.setText(str(source))
    w.dest.setText(str(out/('strict.mxb' if mixed else 'px5.pcs')))
    w.count.setValue(64)
    w.reps.setValue(2)
    steps=iter([(1,'inspect'),(2,'compress'),(4,'external'),(6,'benchmark'),(3,'decode'),(5,'analysis')])
    def run():
        try:
            if w.queue.running:
                QTimer.singleShot(150,run)
                return
            if w.queue.jobs:
                (out/'jobs.json').write_text(json.dumps(w.queue.jobs,indent=2),encoding='utf8')
                if w.queue.jobs[-1]['state']!='Completed':
                    raise RuntimeError(str(w.queue.jobs[-1]))
            step=next(steps,None)
            if step:
                page,mode=step
                w.nav.setCurrentRow(page)
                w.actions[mode].click()
                QTimer.singleShot(200,run)
                return
            for k,file in [('verification','verification.json'),('report','report.md'),('records','selected.json'),
                           ('manifest','manifest.json'),('csv','benchmark.csv'),('figure','pair.png'),('figure','pair.svg')]:
                w.write(k,out/file)
            w.filter.setText('AnalysisJetsAuxDyn.pt')
            for i in range(9):
                if i==5:
                    w.theme.setCurrentIndex(1)
                w.nav.setCurrentRow(i)
                QApplication.processEvents()
                w.grab().save(str(shots/f'{i+1:02}.png'))
            (out/'success').write_text('completed')
            QApplication.exit(0)
        except Exception:
            (out/'failure').write_text(traceback.format_exc(),encoding='utf8')
            QApplication.exit(1)
    QTimer.singleShot(300,run)
