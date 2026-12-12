import sys,os
from pathlib import Path

def main():
    for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
        os.environ[k]='1'
    if '--worker' in sys.argv:
        from studio.workers import worker
        return worker(sys.argv[-1])
    from PySide6.QtWidgets import QApplication
    from studio.ui import Window
    app=QApplication(sys.argv)
    app.setApplicationName('PhysCompress Studio')
    home=Path(os.environ.get('PHYS_STUDIO_HOME',Path.home()/'.physcompress-studio'))
    w=Window(home)
    w.show()
    if '--demo' in sys.argv:
        from studio.demo import demo
        demo(w,Path(sys.argv[-2]),Path(sys.argv[-1]))
    return app.exec()

if __name__=='__main__':
    sys.exit(main())
