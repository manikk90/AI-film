#!/usr/bin/env python3
"""Bake the authoritative portable scene into a Blender transfer job. No Blender required to prepare.
The receiver uses mesh shape keys, not an editable native skeleton. Original source rigs remain separate.
"""
import argparse,json,subprocess,hashlib
from pathlib import Path
import numpy as np
from rig_runtime import state,position
from production_preflight import blender_path

def prepare(html,out):
    html=Path(html).resolve();out=Path(out);out.mkdir(parents=True,exist_ok=True);q=json.JSONDecoder().raw_decode(html.read_text().split('const DATA=/*BOB_V2*/',1)[1])[0];s=q['scene'];assets=q['assets'];n=round(s['duration']*s['fps']);
    if n>600:raise ValueError('Baked native transfer limited to 600 frames; split sequence')
    frames={}
    for e in s['entities']:
        frames[e['id']+'__location']=np.asarray([position(e,i/s['fps'],s,assets) for i in range(n)],np.float32)
        if e['kind']=='actor':frames[e['id']+'__vertices']=np.asarray([state(assets[e['asset_id']],e,i/s['fps'])[0] for i in range(n)],np.float32)
    cache=out/'evaluated_frames.npz';np.savez_compressed(cache,**frames);meta={'schema':'bob.blenderjob/4','source_html':str(html),'source_sha256':hashlib.sha256(html.read_bytes()).hexdigest(),'frames':n,'fps':s['fps'],'duration':s['duration'],'cache':str(cache.resolve()),'entities':len(s['entities']),'limitations':'Evaluated geometry and positions; native Blender adapter uses baked shape keys, not original editable armatures. Actual Blender run required.'};(out/'job.json').write_text(json.dumps(meta,indent=2));return meta

def launch(html,job,blend,executable=None):
    exe=blender_path(executable)
    if not exe:raise RuntimeError('Blender executable unavailable. Transfer job prepared; run on authorized workstation with Blender 4.x.')
    script=Path(__file__).with_name('blender_v3_bridge.py');subprocess.run([exe,'-b','--python-exit-code','1','--python',str(script),'--',str(Path(html).resolve()),str(Path(blend).resolve()),job['cache']],check=True)
    if not Path(blend).is_file():raise RuntimeError('Blender returned without output file')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('html');p.add_argument('out');p.add_argument('--blend');p.add_argument('--blender');a=p.parse_args();q=prepare(a.html,a.out);print(json.dumps(q,indent=2));launch(a.html,q,a.blend,a.blender) if a.blend else None
