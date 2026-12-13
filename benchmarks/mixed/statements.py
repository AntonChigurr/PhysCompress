from pathlib import Path
import re,subprocess
files=[Path('PhysCompress/Signed'+name+'.lean') for name in ('Geometry','Witnesses')]
text='import PhysCompress.SignedWitnesses\nset_option pp.universes false\n'
for path in files:
    for name in re.findall(r'^theorem (\w+)',path.read_text(encoding='utf8'),re.M):
        text+='#check @PhysCompress.Signed.'+name+'\n'
Path('tmp/b/statements.lean').write_text(text)
data=subprocess.check_output(['lake','env','lean','tmp/b/statements.lean'])
Path('docs/E3_2_B_THEOREM_STATEMENTS.txt').write_bytes(data)
