"""Restore requested components to an empty Linux x86_64 folder using Python 3.12, Git, uv and npm."""
import json,subprocess as sp,sys,os,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
spec=json.loads(Path('sources.json').read_text())
def run(*cmd,cwd='.'):
 sp.run(cmd,cwd=cwd,check=True)
def repo(name):
 url,rev=spec[name]
 if not Path(name).exists():
  run('git','init',name)
  run('git','fetch','--depth=1',url,rev,cwd=name)
  run('git','checkout','--detach','FETCH_HEAD',cwd=name)
 if sp.check_output(['git','rev-parse','HEAD'],cwd=name,text=True).strip()!=rev:raise SystemExit('Unexpected checkout '+name)
def env(name,*extra):
 p=Path(name)/'bin/python'
 if not p.exists():run('uv','venv','--python','3.12',name)
 run('uv','pip','install','--python',str(p),'-r',name+'.txt',*extra)
def download(url,path,digest):
 if not Path(path).exists():run('curl','-fLsS','--retry','3',url,'-o',path)
 if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=digest:raise SystemExit('Checksum mismatch for '+path)
for arg in sys.argv[1:]:
 if arg=='web':
  if Path('studio/node_modules').exists():raise SystemExit('Use a fresh studio directory')
  run('npm','ci','--ignore-scripts','--no-audit','--no-fund',cwd='studio')
  run('node','check.mjs',cwd='studio')
 elif arg=='qc':
  repo('blender-mcp')
  env('v','./blender-mcp')
  download(*spec['pose'])
  run('v/bin/python','posecheck.py')
 elif arg=='depth':
  repo('Depth-Anything-V2')
  env('depthenv','--torch-backend','cpu')
  download(*spec['depth'])
  run('depthenv/bin/python','testdepth.py')
 elif arg=='godot':
  repo('godot-mcp')
  if Path('godot-mcp/node_modules').exists():raise SystemExit('Use a fresh Godot checkout')
  run('npm','ci','--ignore-scripts','--no-audit','--no-fund',cwd='godot-mcp')
  run('npm','run','build',cwd='godot-mcp')
 elif arg=='unreal':
  repo('unreal-mcp')
  run('git','apply','../unreal-compat.patch',cwd='unreal-mcp')
  env('ue','./unreal-mcp/Python')
 elif arg=='sound':
  for name in ['ACE-Step','MMAudio']:repo(name)
  env('soundenv','--torch-backend','cpu','./ACE-Step','./MMAudio')
 elif arg=='materials':
  download(*spec['mm'])
  if Path('material_maker_1_8_linux').exists():raise SystemExit('Use an empty project directory')
  run('tar','xzf','mm.tgz')
 elif arg=="toon":
  repo("ToonCrafter")
  if not Path("toonenv/bin/python").exists():run("uv","venv","--python","3.10","toonenv")
  run("uv","pip","install","--python","toonenv/bin/python","--torch-backend","cpu","-r","toonenv.txt")
 elif arg=="toon-source":repo('ToonCrafter')
 else:raise SystemExit('Select web qc depth godot unreal materials sound or toon-source')
