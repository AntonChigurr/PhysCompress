"""Windows directory distribution, including installed dependency notices."""
from pathlib import Path
import sys,shutil,importlib.metadata as md
from PIL import Image,ImageDraw
import PyInstaller.__main__ as py

base=Path(__file__).resolve().parents[1]
res=base/'studio/resources'
ico=res/'studio.ico'
im=Image.new('RGBA',(256,256),'#112735')
d=ImageDraw.Draw(im)
for y in [48,104,160]:
    d.line((40,y,128,128,216,256-y),fill='#40d6bd',width=12)
    for x,v in ((40,y),(216,256-y)):
        d.ellipse((x-11,v-11,x+11,v+11),fill='white')
im.save(ico)
name='PhysCompressStudio'
dist=base/'dist'
if (base/'build/windows-release/physcompress.exe').exists():
    dist=dist/'release-rc1'
build=base/'build'
build.mkdir(exist_ok=True)
version=build/'studio-version.txt'
version.write_text("""VSVersionInfo(ffi=FixedFileInfo(filevers=(1,0,0,1),prodvers=(1,0,0,1),mask=63,flags=2,OS=262148,fileType=1,subtype=0,date=(0,0)),kids=[StringFileInfo([StringTable('040904B0',[StringStruct('ProductName','PhysCompress Studio'),StringStruct('ProductVersion','1.0.0-rc.1'),StringStruct('FileVersion','1.0.0-rc.1')])]),VarFileInfo([VarStruct('Translation',[1033,1200])])])""")
native=build/'windows-release'/'physcompress.exe'
extra=['--add-binary',str(native)+';.'] if native.is_file() else []
assert native.is_file()
py.run([*extra,'--noconfirm','--onedir','--windowed','--name',name,'--icon',str(ico),'--version-file',str(version),
        '--distpath',str(dist),'--workpath',str(build),'--specpath',str(build),
        '--paths',str(base),'--paths',str(base/'python'),'--add-data',str(res)+';studio/resources',
        '--collect-all','flint','--collect-all','uproot','--collect-all','awkward',
        '--collect-all','awkward_cpp','--hidden-import','matplotlib.backends.backend_qtagg',
        '--hidden-import','matplotlib.backends.backend_svg',
        '--exclude-module','tkinter','--exclude-module','IPython','--exclude-module','torch',
        str(base/'studio/launch.py')])
out=dist/name/'licenses'
out.mkdir(exist_ok=True)
for file in ('requirements-e1.txt','requirements-atlas.txt','requirements-studio.txt'):
    for row in (base/file).read_text().splitlines():
        if '==' not in row:
            continue
        pkg=md.distribution(row.split('==')[0])
        for f in pkg.files or []:
            if any(k in f.name.lower() for k in ('license','copying','notice')) and f.suffix not in ('.py','.pyc'):
                dest=out/pkg.name/str(f).replace('..','_')
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(pkg.locate_file(f),dest)
shutil.copytree(res/'licenses',out/'Qt',dirs_exist_ok=True)
shutil.copyfile(Path(sys.base_prefix)/'LICENSE.txt',out/'Python.txt')
if native.is_file():
    shutil.copyfile(build/'deps'/'LICENSE',out/'Zstandard.txt')
    shutil.copytree(base/'cpp'/'licenses',out/'native',dirs_exist_ok=True)
for file in base.glob('LICENSE*'):
    shutil.copy(file,out)

(out/'inventory.txt').write_text(''.join(sorted(f'{p.name}=={p.version}\n' for p in md.distributions())),encoding='utf8')
from e4_notices import notices
notices(out)
