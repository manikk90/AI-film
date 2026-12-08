#!/usr/bin/env python3
"""Embed prepared mesh and scene manifest in the portable V2 viewer."""
import argparse,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def build(scene,mesh,out):
    s=json.loads(Path(scene).read_text()); m=json.loads(Path(mesh).read_text()); assert s['schema']=='bob.meshscene/2' and m['schema']=='bob.mesh/2'
    assert m['license']!='UNKNOWN' and m['bone_count']>0 and m['vertex_count']>0
    assert len({e['id'] for e in s['entities']})==len(s['entities'])
    assert all(e['scale']>0 and math.isfinite(e['scale']) for e in s['entities'])
    for sh in s['shots']:
        assert all(abs(sh[k]*s['fps']-round(sh[k]*s['fps']))<1e-6 for k in ['start','end'])
    assert all(e.get('clip','Survey') in m['clips'] for e in s['entities'] if e['kind']=='actor')
    template=(ROOT/'assets/mesh_studio.html').read_text(); assert template.count('/*BOB_V2*/null')==1
    payload=json.dumps({'scene':s,'mesh':m},separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    Path(out).write_text(template.replace('/*BOB_V2*/null','/*BOB_V2*/'+payload));print('Built',out)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('scene');p.add_argument('mesh');p.add_argument('output');a=p.parse_args();build(a.scene,a.mesh,a.output)
