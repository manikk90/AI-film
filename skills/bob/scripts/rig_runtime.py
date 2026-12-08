"""Shared sampled-skin math for additive asset-axis joint rotations and point attachments.
Not a full animation retargeter or native IK editor. Y-up normalized asset space."""
import base64, math
from functools import lru_cache
import numpy as np
from scipy.spatial.transform import Rotation

@lru_cache(maxsize=64)
def array(b64,dtype):return np.frombuffer(base64.b64decode(b64),dtype=dtype)

def clip_state(asset,e,t):
    stopped='Survey' in asset['clips'] and t>=e.get('stop',1e9);name='Survey' if stopped else e['clip'];c=asset['clips'][name];tt=t-e['stop'] if stopped else t
    # Authored one-shot Action clips hold their final pose, rather than loop on the last frame.
    f=(min(max(tt,0),c['duration']) if c.get('once') else (tt%c['duration']))/c['duration']*(c['count']-1)
    a=int(f);b=min(a+1,c['count']-1);return c,a,b,f-a

def lerp_frame(c,key,shape,a,b,f):
    x=array(c[key],'<f4').reshape(c['count'],*shape);return x[a]*(1-f)+x[b]*f

def state(asset,e,t,mesh=True):
    c,a,b,f=clip_state(asset,e,t);n=asset['bone_count'];p=lerp_frame(c,'joint_frames',(n,3),a,b,f);edits=e.get('pose',{})
    if not edits:return (lerp_frame(c,'frames',(asset['vertex_count'],3),a,b,f) if mesh else None,p)
    if not asset.get('rig'):raise ValueError('This asset does not expose editable rig data')
    names=asset['joint_names'];rig=asset['rig'];parents=rig['parents'];D=[None]*n
    def solve(i):
        if D[i] is not None:return D[i]
        x=np.eye(4);degrees=edits.get(names[i],[0,0,0]);R=Rotation.from_euler('xyz',degrees,degrees=True).as_matrix();x[:3,:3]=R;x[:3,3]=p[i]-R@p[i];D[i]=(solve(parents[i]) if parents[i]>=0 else np.eye(4))@x;return D[i]
    Ds=np.array([solve(i) for i in range(n)]);p2=(np.einsum('nij,nj->ni',Ds,np.column_stack([p,np.ones(n)])))[:,:3]
    if not mesh:return None,p2
    S=lerp_frame(c,'skin_frames',(n,3,4),a,b,f);J=array(rig['joints'],'<u2').reshape(-1,4);W=array(rig['weights'],'<f4').reshape(-1,4);V=array(rig['bind'],'<f4').reshape(-1,3);H=np.column_stack([V,np.ones(len(V))]);T=np.einsum('nij,njk->nik',Ds[:,:3,:3],S);T[:,:,3]+=Ds[:,:3,3];v=np.einsum('vk,vkij,vj->vi',W,T[J],H);return v,p2

def transform(v,e,p):
    a=math.radians(e['yaw']);r=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);return np.asarray(v)*e['scale']@r.T+np.asarray(p)

def motion_position(e,t):
    ks=e.get('motion',[]);return np.array([np.interp(t,[k['time'] for k in ks],[k['position'][j] for k in ks]) for j in range(3)]) if ks else np.asarray(e['position'],float)

def position(e,t,scene,assets):
    at=e.get('attachment')
    if not at:return motion_position(e,t)
    a=next(a for a in scene['entities'] if a['id']==at['actor_id']);m=assets[a['asset_id']];_,j=state(m,a,t,False);p=transform(j[m['joint_names'].index(at['joint'])],a,motion_position(a,t));return p+np.asarray(at['offset_m'],float)
