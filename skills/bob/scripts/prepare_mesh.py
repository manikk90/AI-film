#!/usr/bin/env python3
"""Bake a licensed embedded glTF mesh/skin into portable sampled vertex tracks.
Limited to one skinned mesh primitive, TRS nodes, LINEAR channels, embedded buffers.
The original rigged glTF remains the authority; baked tracks are browser previews.
"""
import argparse
import base64
import json
from gltf_io import read_document
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation, Slerp


def prepare(path, fps=12):
    d,buffers=read_document(path)
    if len([n for n in d['nodes'] if 'skin' in n and 'mesh' in n])!=1:raise ValueError('Portable renderer supports one skinned mesh node; use native Blender for complex rigs')
    def acc(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]
        dtype = np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
        n = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
        stride = v.get('byteStride', n*dtype.itemsize)
        return np.ndarray((a['count'],n), dtype=dtype, buffer=buffers[v['buffer']], offset=v.get('byteOffset',0)+a.get('byteOffset',0), strides=(stride,dtype.itemsize)).copy()
    nodes = d['nodes']; mi = next(i for i,n in enumerate(nodes) if 'skin' in n and 'mesh' in n)
    mesh = d['meshes'][nodes[mi]['mesh']];
    if len(mesh['primitives'])!=1:raise ValueError('Portable skin preview supports one primitive; use native Blender for multi-material rigs')
    p = mesh['primitives'][0]; at=p['attributes']; pos=acc(at['POSITION']); uv=acc(at['TEXCOORD_0']); joints=acc(at['JOINTS_0']); weights=acc(at['WEIGHTS_0']).astype(float)
    weights/=np.maximum(weights.sum(1,keepdims=True),1e-8)
    ix=acc(p['indices']).ravel() if 'indices' in p else np.arange(len(pos))
    skin=d['skins'][nodes[mi]['skin']]; inv=acc(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    roots=d['scenes'][d.get('scene',0)]['nodes']; base=[]
    for n in nodes:
        assert 'matrix' not in n, 'Matrix nodes unsupported'
        base.append({'translation':np.array(n.get('translation',[0,0,0]),float),'rotation':np.array(n.get('rotation',[0,0,0,1]),float),'scale':np.array(n.get('scale',[1,1,1]),float)})
    homo=np.column_stack([pos,np.ones(len(pos))])
    def pose(trs, return_joints=False):
        worlds=[None]*len(nodes)
        def walk(i,parent):
            v=trs[i]; m=np.eye(4);m[:3,:3]=Rotation.from_quat(v['rotation']).as_matrix()@np.diag(v['scale']);m[:3,3]=v['translation'];worlds[i]=parent@m
            for k in nodes[i].get('children',[]):walk(k,worlds[i])
        for r in roots:walk(r,np.eye(4))
        jm=np.array([worlds[j]@ib for j,ib in zip(skin['joints'],inv)])
        v=np.einsum('vk,vkij,vj->vi',weights,jm[joints],homo)[:,:3]
        return (v,np.array([worlds[j][:3,3] for j in skin['joints']]),jm) if return_joints else v
    rest=pose(base); lo=rest.min(0); hi=rest.max(0); origin=np.array([(hi[0]+lo[0])/2,lo[1],(hi[2]+lo[2])/2]); scale=1/(hi[1]-lo[1]); clips={}; normalizer=np.eye(4);normalizer[:3,:3]*=scale;normalizer[:3,3]=-origin*scale
    for a in d.get('animations',[]):
        tracks=[]; end=0
        for c in a['channels']:
            s=a['samplers'][c['sampler']]; assert s.get('interpolation','LINEAR')=='LINEAR'; t=acc(s['input']).ravel(); v=acc(s['output']); prop=c['target']['path']; end=max(end,float(t[-1])); tracks.append((c['target']['node'],prop,t,v,Slerp(t,Rotation.from_quat(v)) if prop=='rotation' else None))
        count=max(2,int(round(end*fps))+1); times=np.linspace(0,end,count); frames=[]; joint_frames=[]; skin_frames=[]
        for t in times:
            trs=[dict(v) for v in base]
            for i,prop,ts,vs,slerp in tracks:
                tt=np.clip(t,ts[0],ts[-1]);trs[i][prop]=slerp([tt]).as_quat()[0] if slerp else np.array([np.interp(tt,ts,vs[:,k]) for k in range(vs.shape[1])])
            v,jp,jm=pose(trs,True);frames.append(((v-origin)*scale).astype('<f4'));joint_frames.append(((jp-origin)*scale).astype('<f4'));skin_frames.append((normalizer@jm)[:,:3,:].astype('<f4'))
        frames=np.array(frames,dtype='<f4');clips[a['name']]={'duration':end,'count':count,'frames':base64.b64encode(frames.tobytes()).decode(),'joint_frames':base64.b64encode(np.asarray(joint_frames,dtype='<f4').tobytes()).decode(),'skin_frames':base64.b64encode(np.asarray(skin_frames,dtype='<f4').tobytes()).decode(),'once':bool(a.get('extras',{}).get('bob_once',False))}
    parent={c:i for i,n in enumerate(nodes) for c in n.get('children',[])};jointmap={j:i for i,j in enumerate(skin['joints'])};parents=[]
    for j in skin['joints']:
        pnode=parent.get(j,-1)
        while pnode>=0 and pnode not in jointmap:pnode=parent.get(pnode,-1)
        parents.append(jointmap.get(pnode,-1))
    enc=lambda a,dt:base64.b64encode(np.asarray(a,dtype=dt).tobytes()).decode()
    rig={'parents':parents,'bind':enc(pos,'<f4'),'joints':enc(joints,'<u2'),'weights':enc(weights,'<f4')}
    texture=d['images'][d['textures'][d['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']
    return {'schema':'bob.mesh/2','source_name':Path(path).name,'attribution':d['asset'].get('copyright','UNKNOWN'),'license':d['asset'].get('extras',{}).get('bob_license') or ('CC-BY-4.0' if 'CC-BY 4.0' in d['asset'].get('copyright','') else 'UNKNOWN'),'vertex_count':len(pos),'triangle_count':len(ix)//3,'bone_count':len(skin['joints']),'joint_names':[nodes[j].get('name','joint_'+str(j)) for j in skin['joints']],'indices':ix.tolist(),'uv':uv.ravel().tolist(),'texture':texture,'rest':((rest-origin)*scale).astype(float).ravel().tolist(),'bounds_m':((hi-lo)*scale).tolist(),'clips':clips,'bake_fps':fps,'rig':rig,'limitations':'Sampled skin deformation with additive asset-axis joint rotations; original glTF source retained. No live IK or retargeting.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');p.add_argument('--fps',type=int,default=12);a=p.parse_args();d=prepare(a.input,a.fps);Path(a.output).write_text(json.dumps(d,separators=(',',':')));print({k:d[k] for k in ('vertex_count','triangle_count','bone_count','bounds_m','license')});print({k:(v['duration'],v['count']) for k,v in d['clips'].items()})
