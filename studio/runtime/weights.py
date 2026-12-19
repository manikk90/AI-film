"""Python 3.11+. Default operation is local audit. Use --fetch NAME for one model."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
models=json.loads(Path(__file__).with_name('models.json').read_text())
ap=argparse.ArgumentParser()
ap.add_argument('--fetch',choices=list(models))
args=ap.parse_args()
def check(p,r):
 if not p.is_file() or p.stat().st_size!=r['size']:return False
 sha=hashlib.sha256() if len(r['hash'])==64 else hashlib.sha1(('blob '+str(r['size'])+'\0').encode())
 with p.open('rb') as f:
  for data in iter(lambda:f.read(2**20),b''):sha.update(data)
 return sha.hexdigest()==r['hash']
for k,items in models.items():
 required=sum(r['size'] for r in items)
 todo=[r for r in items if not check(Path(r['path']),r)]
 print(k,required,'bytes,',len(items)-len(todo),'of',len(items),'verified')
 if k!=args.fetch:continue
 if sum(r['size'] for r in todo)>shutil.disk_usage('.').free:raise SystemExit('Insufficient space for this model')
 for r in todo:
  p=Path(r['path']);tmp=p.with_suffix('.part')
  if p.exists():raise SystemExit(f'Existing file differs: {p}')
  p.parent.mkdir(exist_ok=True,parents=True)
  if not check(tmp,r):
   subprocess.run(['curl','-fLsS','--retry','3','-C','-','-o',str(tmp),r['url']],check=True)
  if not check(tmp,r):raise SystemExit(f'Checksum mismatch {tmp}')
  tmp.rename(p)
