from pathlib import Path
import json,hashlib,subprocess,struct
from concurrent.futures import ThreadPoolExecutor
import uproot
base=Path('tmp/b')
(base/'Math/GenVector').mkdir(parents=True,exist_ok=True)
out=Path('results/e3_2_b/manifests')
atlas='https://gitlab.cern.ch/atlas/athena/-/raw/release/24.0.21/Event/xAOD/'
root='https://raw.githubusercontent.com/root-project/root/v6-28-10/'
urls={k.split('/')[-1]:atlas+k for k in ('xAODMuon/Root/Muon_v1.cxx','xAODMuon/xAODMuon/versions/Muon_v1.h','xAODJet/Root/Jet_v1.cxx','xAODJet/xAODJet/JetTypes.h','xAODJet/xAODJet/JetAccessors.h','xAODBase/xAODBase/IParticle.h')}
for h in ('PtEtaPhiM4D','PtEtaPhiE4D','etaMax','GenVector_exception','PxPyPzE4D','eta'):
    k='Math/GenVector/'+h+'.h'
    urls[k]=root+'math/genvector/inc/'+k
urls['Math/Math.h']=root+'math/mathcore/inc/Math/Math.h'
urls['TLorentzVector.h']=root+'math/physics/inc/TLorentzVector.h'
urls['record.json']='https://opendata.cern.ch/api/records/80001'
def fetch(item):
    k,url=item
    p=base/k
    if not p.exists() or (k=='record.json' and p.stat().st_size<21463055):
        subprocess.run(['curl.exe','-fsSL','--max-time','240','--compressed','--retry','1',url,'-o',str(p)],check=True)
    return k,dict(url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
ref=json.loads(Path('results/e2_4_1/manifests/80001.json').read_bytes())
path=Path('tmp/e241')/ref['local']
assert hashlib.sha256(path.read_bytes()).hexdigest()==ref['sha256']
with uproot.open(path) as f:
    tree=f['CollectionTree']
    release=f['MetaData']['FileMetaDataAux./FileMetaDataAux.productionRelease'].array().to_list()
    print(f.file.root_version,release,tree.num_entries,struct.pack('>d',105.6583715).hex(),flush=True)
    report=dict(source=ref['sha256'],doi=ref['doi'],writer=f.file.root_version,release=release,tree=tree.name,
        schema={k:v for k,v in tree.typenames().items() if k.startswith(('AnalysisJetsAuxDyn.','AnalysisElectronsAuxDyn.','AnalysisPhotonsAuxDyn.','AnalysisMuonsAuxDyn.','MET_Core_AnalysisMETAuxDyn.','EventInfoAuxDyn.')) and k.split('.')[-1] in 'pt eta phi m runNumber lumiBlock eventNumber mpx mpy sumet source name'.split()})
with ThreadPoolExecutor(5) as pool:
    report['sources']=dict(pool.map(fetch,urls.items()))
json.loads((base/'record.json').read_bytes())
assert ref['doi'] in (base/'record.json').read_text(encoding='utf8')
(out/'producer.json').write_text(json.dumps(report,indent=2)+'\n')
