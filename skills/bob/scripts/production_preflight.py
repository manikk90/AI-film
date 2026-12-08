#!/usr/bin/env python3
"""Check production dependencies and asset readiness without installing or spending money."""
import argparse,hashlib,json,shutil,subprocess,sys,importlib.util
from pathlib import Path

def blender_path(explicit=None):
    candidates=[explicit,shutil.which('blender'),'/Applications/Blender.app/Contents/MacOS/Blender']
    return next((str(Path(x).resolve()) for x in candidates if x and Path(x).is_file()),None)
def preflight(registry,scene,explicit=None):
    registry=Path(registry);r=json.loads(registry.read_text());s=json.loads(Path(scene).read_text());ids={a['id']:a for a in r['assets']};checks=[];used={e['asset_id'] for e in s['entities']}
    for k in sorted(used):
        a=ids.get(k);p=(registry.parent/a['path']).resolve() if a else None;valid=bool(p and p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==a['sha256']);checks.append({'asset_id':k,'file_hash_ok':valid,'owner_approved':bool(a and a.get('approved')),'license':a.get('license') if a else None})
    exe=blender_path(explicit);version=None
    if exe:
        try:version=subprocess.check_output([exe,'--version'],text=True,timeout=15).splitlines()[0]
        except (OSError,subprocess.SubprocessError):exe=None
    blockers=[]
    if not exe:blockers.append('Blender executable not available')
    if not all(x['file_hash_ok'] for x in checks):blockers.append('Missing or mismatched source asset')
    if not all(x['owner_approved'] for x in checks):blockers.append('Source assets are not all owner-approved; benchmark only')
    return {'blender':exe,'blender_version':version,'ffmpeg':shutil.which('ffmpeg'),'python_modules':{x:bool(importlib.util.find_spec(x)) for x in ['numpy','scipy','trimesh','playwright','vtk','skimage']},'assets':checks,'production_blockers':blockers,'can_run_blender_benchmark':bool(exe and all(x['file_hash_ok'] for x in checks))}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('registry');p.add_argument('scene');p.add_argument('--blender');p.add_argument('--out');a=p.parse_args();q=preflight(a.registry,a.scene,a.blender);txt=json.dumps(q,indent=2);print(txt);Path(a.out).write_text(txt) if a.out else None
