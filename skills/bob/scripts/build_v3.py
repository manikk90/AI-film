#!/usr/bin/env python3
"""V3 asset registry, static GLB import, and guarded scene compiler."""
import argparse, base64, hashlib, json, math, os, tempfile
from pathlib import Path
import numpy as np
import trimesh
from prepare_mesh import prepare
from validate_v3 import validate, ident
ROOT=Path(__file__).resolve().parents[1]

def require(ok,msg):
    if not ok: raise ValueError(msg)

def static_mesh(path):
    scene=trimesh.load(path,force='scene',process=False)
    parts=[]
    for node in scene.graph.nodes_geometry:
        transform,name=scene.graph[node]; g=scene.geometry[name].copy(); g.apply_transform(transform)
        require(len(g.faces)>0 and np.isfinite(g.vertices).all(),'Invalid mesh')
        colors=np.asarray(g.visual.to_color().face_colors if hasattr(g.visual,'to_color') else g.visual.face_colors)
        # Preserve per-face base colors, not full PBR or texture.
        for color in np.unique(colors[:,:3],axis=0):
            fs=g.faces[np.all(colors[:,:3]==color,axis=1)]; ids,ix=np.unique(fs,return_inverse=True)
            parts.append({'vertices':g.vertices[ids].round(5).ravel().tolist(),'indices':ix.ravel().tolist(),'color':'#'+''.join(f'{int(c):02x}' for c in color)})
    v=np.concatenate([np.array(p['vertices']).reshape(-1,3) for p in parts]); lo=v.min(0); hi=v.max(0)
    return {'kind':'static','parts':parts,'bounds_m':(hi-lo).tolist(),'triangle_count':sum(len(p['indices'])//3 for p in parts),'vertex_count':sum(len(p['vertices'])//3 for p in parts)}

def compile_asset(path,entry,sha,cache_dir=None):
    if cache_dir:
        root=Path(cache_dir);root.mkdir(parents=True,exist_ok=True)
        recipe=hashlib.sha256(b''.join((ROOT/'scripts'/name).read_bytes() for name in ['build_v3.py','prepare_mesh.py','gltf_io.py'])).hexdigest()
        key=hashlib.sha256((sha+'|'+entry['kind']+'|'+recipe+'|'+str(np.__version__)+'|'+str(trimesh.__version__)).encode()).hexdigest();fp=root/(key+'.json')
        if fp.is_file():
            try:
                q=json.loads(fp.read_text());m=q['mesh'];payload=json.dumps(m,separators=(',',':'),allow_nan=False).encode();require(q['key']==key and hashlib.sha256(payload).hexdigest()==q['payload_sha256'],'cache hash mismatch');return m,True
            except (OSError,ValueError,KeyError,TypeError):pass
    if entry['kind']=='skinned':m=prepare(path);m['kind']='skinned'
    else:m=static_mesh(path)
    if cache_dir:
        payload=json.dumps(m,separators=(',',':'),allow_nan=False).encode();temp=None
        try:
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=root,delete=False) as f:temp=Path(f.name);json.dump({'key':key,'payload_sha256':hashlib.sha256(payload).hexdigest(),'mesh':m},f,separators=(',',':'))
            temp.replace(fp)
        finally:
            if temp and temp.exists():temp.unlink()
    return m,False

def build(registry,scene,out,report,cache_dir=None):
    registry=Path(registry); r=json.loads(registry.read_text()); s=json.loads(Path(scene).read_text()); require(r['schema']=='bob.registry/3','registry schema'); require(s['schema']=='bob.meshscene/3','scene schema'); assets={}; manifest={};cache_hits=0
    for a in r['assets']:
        key=a['id']; require(ident(key) and key not in assets,'duplicate asset ID'); require(a.get('license') in ('CC0-1.0','CC-BY-4.0','original-demo'),'license missing or unapproved'); p=(registry.parent/a['path']).resolve(); require(p.is_file(),'missing asset '+key); sha=hashlib.sha256(p.read_bytes()).hexdigest(); require(sha==a['sha256'],'source hash mismatch '+key)
        require(a.get('kind') in ('skinned','static'),'invalid asset kind'); require(isinstance(a.get('version'),str) and a['version'] and a.get('source'),'missing version/source')
        m,hit=compile_asset(p,a,sha,cache_dir);cache_hits+=int(hit)
        if a['kind']=='skinned':require(m['license']==a['license'],'license mismatch')
        assets[key]=m; manifest[key]={**a,'bounds_m':m['bounds_m'],'vertices':m['vertex_count'],'triangles':m['triangle_count']}
    checks=validate(s,assets,manifest)
    s['asset_registry']=manifest; s['quality_status']='TECHNICAL BENCHMARK ONLY'; s['quality_gates']={k:'pending visual approval' for k in ['character','location','environment','lighting','performance','camera','render']}; s['quality_gates']['asset_resolution']='pass'; s['quality_gates']['asset_version_lock']='pass'; s['quality_gates']['timing']='pass'; s['quality_gates']['scene_validation']='pass'
    first=next(({'clips':{k:{'duration':v['duration'],'count':v['count']} for k,v in a['clips'].items()},'triangle_count':a['triangle_count'],'bone_count':a['bone_count']} for a in assets.values() if a['kind']=='skinned'),{'clips':{},'triangle_count':0,'bone_count':0}); payload=json.dumps({'scene':s,'mesh':first,'assets':assets},separators=(',',':'),allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026'); tpl=(ROOT/'assets/mesh_studio_v3.html').read_text(); require(tpl.count('/*BOB_V2*/null')==1,'missing template marker'); Path(out).write_text(tpl.replace('/*BOB_V2*/null','/*BOB_V2*/'+payload)); Path(report).write_text(json.dumps({'schema':'bob.qc/3','gates':s['quality_gates'],'registry':manifest,'entity_count':len(s['entities']),'duration':s['duration'],'status':s['quality_status'],'validated':checks,'cache_hits':cache_hits},indent=2));print('Built',out,len(assets),'assets',len(s['entities']),'entities')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('registry');p.add_argument('scene');p.add_argument('output');p.add_argument('report');p.add_argument('--cache-dir');a=p.parse_args();build(a.registry,a.scene,a.output,a.report,a.cache_dir)
