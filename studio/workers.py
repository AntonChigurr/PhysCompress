from pathlib import Path
import traceback,json,os

def worker(folder):
    base=Path(folder)
    def tick(i,n,text):
        if (base/'cancel').exists():
            raise InterruptedError('Cancelled')
        with (base/'log').open('a',encoding='utf8') as f:
            f.write(json.dumps([i,n,text])+'\n')
    try:
        from .services import PythonBackend
        req=json.loads((base/'job').read_bytes())
        result=PythonBackend().run(req,tick)
        (base/'result').write_text(json.dumps(result,allow_nan=False),encoding='utf8')
    except BaseException as error:
        (base/'error').write_text(traceback.format_exc(),encoding='utf8')
        return 2 if isinstance(error,InterruptedError) else 1
    return 0
