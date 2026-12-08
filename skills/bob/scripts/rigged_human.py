#!/usr/bin/env python3
"""Original stylized test characters. Not a scan, licensed third-party base, or approved likeness.
Generate a real glTF skin, joint weights and reproducible two-bone IK animation.
Coordinates Y-up, front +Z, meters. All sample assets are synthetic."""
import base64, io, json, math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from PIL import Image
from skimage.measure import marching_cubes

# Joint positions in a relaxed A pose. Anatomical left = actor's +X.
NAMES=['pelvis','spine','chest','neck','head','L_shoulder','L_elbow','L_wrist','R_shoulder','R_elbow','R_wrist','L_hip','L_knee','L_ankle','R_hip','R_knee','R_ankle']
PARENTS=[-1,0,1,2,3,2,5,6,2,8,9,0,11,12,0,14,15]
BASE=np.array([[0,.91,0],[0,1.08,0],[0,1.34,0],[0,1.48,0],[0,1.60,.015],[.22,1.37,0],[.37,1.12,.015],[.46,.88,.035],[-.22,1.37,0],[-.37,1.12,.015],[-.46,.88,.035],[.105,.91,0],[.11,.49,.025],[.11,.105,0],[-.105,.91,0],[-.11,.49,.025],[-.11,.105,0]],float)

def ellipsoid(c,r,n=16,m=12):
    c=np.array(c);r=np.array(r);vs=[c+[0,r[1],0]];fs=[]
    for j in range(1,m):
        a=math.pi*j/m
        for i in range(n):
            b=2*math.pi*i/n;vs.append(c+r*np.array([math.sin(a)*math.cos(b),math.cos(a),math.sin(a)*math.sin(b)]))
    vs.append(c-[0,r[1],0]);last=len(vs)-1
    for i in range(n):fs.append([0,1+(i+1)%n,1+i])
    for j in range(m-2):
        for i in range(n):
            a=1+j*n+i;b=1+j*n+(i+1)%n;fs.extend([[a,b,a+n],[b,b+n,a+n]])
    for i in range(n):fs.append([last,last-n+i,last-n+(i+1)%n])
    return np.array(vs),np.array(fs,np.uint32)

def smooth_union(parts,step=.035):
    # Smooth minimum of ellipsoid distance estimates; mesh extraction, not disconnected primitive surfaces.
    lo=np.min([np.array(c)-np.array(r) for c,r in parts],axis=0)-.07;hi=np.max([np.array(c)+np.array(r) for c,r in parts],axis=0)+.07
    axes=[np.arange(a,b+step,step) for a,b in zip(lo,hi)];X,Y,Z=np.meshgrid(*axes,indexing='ij',sparse=True);d=None
    for c,r in parts:
        z=(np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)-1)*min(r)
        if d is None:d=z
        else:
            h=np.clip((.047-np.abs(d-z))/.047,0,1);d=np.minimum(d,z)-h*h*.047*.25
    v,f,_,_=marching_cubes(d.astype('float32'),0,spacing=(step,)*3,gradient_direction='ascent');return v+lo,f.astype(np.uint32)

def tapered(a,b,r0,r1,n=12,rings=6):
    a=np.array(a);b=np.array(b);axis=(b-a)/np.linalg.norm(b-a);x=np.cross(axis,[0,0,1]);x/=np.linalg.norm(x);z=np.cross(axis,x);v=[];f=[]
    for j in range(rings+1):
        u=j/rings;c=a+(b-a)*u;r=r0*(1-u)+r1*u
        for i in range(n):th=2*math.pi*i/n;v.append(c+r*(x*math.cos(th)+z*math.sin(th)))
    for j in range(rings):
        for i in range(n):q=j*n+i;k=j*n+(i+1)%n;f.extend([[q,k,q+n],[k,k+n,q+n]])
    v.extend([a,b]);l=len(v)-2
    for i in range(n):f.extend([[l,(i+1)%n,i],[l+1,rings*n+i,rings*n+(i+1)%n]])
    return np.array(v),np.array(f,np.uint32)

def make_mesh(keeper=False):
    joints=BASE.copy();shape=np.array([1.07 if keeper else .92,1.0,1.07 if keeper else .94]);joints*=shape
    V=[];F=[];W=[];J=[];UV=[];colors=[]
    palette=['#aa7453' if keeper else '#c18b64','#854a38' if keeper else '#315764','#d1b9a2' if keeper else '#c3a479','#2e2926','#191f21','#e7e0d6','#49342e','#a86e55','#ddc293']
    def add(mesh,ci,weights):
        v,f=mesh;v=v*shape;off=sum(len(x) for x in V);V.append(v);F.append(f+off)
        if callable(weights):ji,ww=weights(v)
        else:ji=np.tile([weights,0,0,0],(len(v),1));ww=np.tile([1.,0,0,0],(len(v),1))
        J.append(ji);W.append(ww);UV.append(np.tile([(ci+.5)/len(palette),.5],(len(v),1)))
    def blend(a,b,center,width,axis=1):
        def f(v):
            t=np.clip((v[:,axis]-center)/width+.5,0,1);return np.tile([a,b,0,0],(len(v),1)),np.column_stack([1-t,t,np.zeros((len(v),2))])
        return f
    # Seamless tunic torso and pelvis, distinct trouser legs, shoes and face details.
    add(smooth_union([([0,.99,0],[.19,.18,.13]),([0,1.19,0],[.18,.24,.125]),([0,1.34,0],[.245,.14,.13])]),1,blend(0,2,1.18,.3))
    add(ellipsoid([0,1.46,0],[.065,.11,.065],12,8),0,3)
    add(ellipsoid([0,1.60,.018],[.108,.145,.111],32,24),0,4)
    add(ellipsoid([0,1.705,-.018],[.109,.060,.107],20,10),3,4)
    # hair back and ears; subtle face features in geometry
    add(ellipsoid([0,1.643,-.060],[.103,.092,.055],16,10),3,4)
    for sign in [-1,1]:
        add(ellipsoid([sign*.104,1.60,.004],[.024,.042,.024],10,8),0,4)
        add(ellipsoid([sign*.04,1.625,.114],[.020,.009,.006],12,8),5,4)
        add(ellipsoid([sign*.04,1.625,.119],[.008,.008,.003],10,8),4,4)
        add(ellipsoid([sign*.042,1.651,.112],[.028,.005,.008],10,6),3,4)
    add(ellipsoid([0,1.593,.121],[.018,.030,.022],14,10),0,4)
    add(ellipsoid([0,1.551,.108],[.036,.008,.012],14,8),7,4)
    if keeper:add(ellipsoid([0,1.572,.112],[.047,.011,.013],16,8),6,4)
    for sign,sh,el,wr,hip,knee,ank in [(1,5,6,7,11,12,13),(-1,8,9,10,14,15,16)]:
        def at(i):return BASE[i]
        # Sleeve merges visually with torso. Flexible weighting around elbow, knee.
        add(tapered(at(sh)-[sign*.035,.015,0],at(el),.085,.063),1,blend(el,sh,1.18,.12))
        add(tapered(at(el),at(wr),.062,.038),0,blend(wr,el,1.02,.14))
        add(ellipsoid(at(el),[.063,.066,.063],12,8),0,el)
        add(ellipsoid(at(wr)+[sign*.024,-.045,.01],[.039,.071,.028],14,10),0,wr)
        add(tapered(at(hip)+[0,.035,0],at(knee),.091,.074),2,blend(knee,hip,.65,.18))
        add(ellipsoid(at(knee),[.075,.076,.075],12,8),2,knee)
        add(tapered(at(knee),at(ank),.073,.047),2,blend(ank,knee,.28,.18))
        add(ellipsoid([sign*.11,.057,.055],[.075,.057,.139],16,10),3,ank)
    # geometric collar, cuff and cloth hem accents
    add(ellipsoid([0,1.385,.105],[.084,.05,.027],14,8),8,2)
    return np.concatenate(V).astype('<f4'),np.concatenate(F).astype('<u4'),np.concatenate(J).astype('<u2'),np.concatenate(W).astype('<f4'),np.concatenate(UV).astype('<f4'),joints,palette

def align(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);cross=np.cross(a,b);d=np.clip(np.dot(a,b),-1,1)
    if np.linalg.norm(cross)<1e-8:
        if d>0:return Rotation.identity()
        axis=np.cross(a,[1,0,0]);axis=axis if np.linalg.norm(axis)>1e-5 else np.cross(a,[0,1,0]);return Rotation.from_rotvec(axis/np.linalg.norm(axis)*math.pi)
    return Rotation.from_rotvec(cross/np.linalg.norm(cross)*math.acos(d))

def solve_two(a,target,l1,l2,pole):
    delta=target-a;length=np.linalg.norm(delta);direction=delta/max(length,1e-9);d=np.clip(length,abs(l1-l2)+1e-5,l1+l2-1e-5)
    pole=np.array(pole,float);pole-=direction*np.dot(pole,direction);pole/=max(np.linalg.norm(pole),1e-9);along=(l1*l1-l2*l2+d*d)/(2*d);bend=math.sqrt(max(0,l1*l1-along*along));return a+direction*along+pole*bend,a+direction*d

def pose(j,t,keeper=False):
    # Bake a 6s walk/stop/reach gesture. Contact is approximate, not mocap.
    root=np.array([0.,0.,0.]);R=[Rotation.identity() for _ in j];P=j.copy()
    moving=not keeper and t<2.0;phase=(t%1.0);ease=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));delay=.38 if keeper else 0;reach=ease((t-2.25-delay)/.65)*(1-ease((t-4.25-delay)/.8));root[1]=(.012*(1-math.cos(4*math.pi*t)) if moving else 0)-.012*reach
    for i in range(len(j)):P[i]+=root
    def limb(i,k,l,target,pole):
        q,z=solve_two(P[i],target,np.linalg.norm(j[k]-j[i]),np.linalg.norm(j[l]-j[k]),pole);P[k]=q;P[l]=z;R[i]=align(j[k]-j[i],q-P[i]);R[k]=align(j[l]-j[k],z-q)
    for side,hip,knee,ank in [(0,11,12,13),(1,14,15,16)]:
        f=(phase+side*.5)%1;target=j[ank].copy()
        if moving:
            # 0.6s stance retracts; 0.4s swing advances/lifts. Fade near stop.
            strength=min(1,(2-t)*4,t*4);u=(f-.6)/.4;target[2]+=(.22-.44*f/.6 if f<.6 else -.22+.44*ease(u))*strength;target[1]+= (0 if f<.6 else .11*math.sin(math.pi*u))*strength
        limb(hip,knee,ank,target,[0,0,1])
    for side,sh,el,wr in [(1,5,6,7),(-1,8,9,10)]:
        target=j[wr].copy()+root
        if moving:target[2]+=side*.17*math.sin(2*math.pi*t)
        # right hand forward, toward object/other actor. Keep hand reachable.
        if side==-1:
            dest=np.array([-.20 if keeper else -.19,1.21 if keeper else 1.26,.32 if keeper else .36]);target=target*(1-reach)+dest*reach
        limb(sh,el,wr,target,[side*.6,-1,0])
        R[wr]=R[el]
    # body and head micro movement
    nod=8*ease((t-3.15)/.25)*(1-ease((t-3.5)/.3)) if keeper else 0;R[4]=Rotation.from_euler('xyz',[nod,2.8*math.sin(t*1.7) if keeper else 1.5*math.sin(t*2),0],degrees=True)
    return P,R

def gltf(path,keeper=False):
    v,f,joints,weights,uv,j,palette=make_mesh(keeper);buf=bytearray();views=[];access=[]
    def acc(x,typ,component):
        x=np.ascontiguousarray(x);buf.extend(b'\0'*((-len(buf))%4));o=len(buf);buf.extend(x.tobytes());views.append({'buffer':0,'byteOffset':o,'byteLength':x.nbytes});a={'bufferView':len(views)-1,'componentType':component,'count':len(x),'type':typ};access.append(a);return len(access)-1
    pa=acc(v,'VEC3',5126);access[pa]['min']=v.min(0).tolist();access[pa]['max']=v.max(0).tolist();fa=acc(f.ravel(),'SCALAR',5125);ja=acc(joints,'VEC4',5123);wa=acc(weights,'VEC4',5126);ua=acc(uv,'VEC2',5126)
    ib=np.repeat(np.eye(4)[None],len(j),axis=0);ib[:,:3,3]=-j;iba=acc(ib.transpose(0,2,1).astype('<f4').reshape(-1,16),'MAT4',5126)
    nodes=[{'name':name,'translation':(j[i]-(j[PARENTS[i]] if PARENTS[i]>=0 else 0)).tolist(),'children':[n for n,p in enumerate(PARENTS) if p==i]} for i,name in enumerate(NAMES)];nodes.append({'name':'HumanMesh','mesh':0,'skin':0})
    anim=[]
    for name,dur in [('Action',6.),('Survey',2.)]:
        ts=np.linspace(0,dur,int(dur*12)+1,dtype='<f4');ti=acc(ts,'SCALAR',5126);access[ti].update(min=[0.],max=[dur]);samplers=[];channels=[];tracks={i:{'translation':[],'rotation':[]} for i in range(len(j))}
        for t in ts:
            P,R=pose(j,float(t) if name=='Action' else 5.5+float(t),keeper if name=='Action' else True)
            for i,p in enumerate(PARENTS):
                pr=R[p] if p>=0 else Rotation.identity();tr=pr.inv().apply(P[i]-P[p]) if p>=0 else P[i];rot=(pr.inv()*R[i]).as_quat();tracks[i]['translation'].append(tr);tracks[i]['rotation'].append(rot)
        for i,track in tracks.items():
            for prop,arr in track.items():
                out=acc(np.array(arr,dtype='<f4'),'VEC3' if prop=='translation' else 'VEC4',5126);samplers.append({'input':ti,'output':out,'interpolation':'LINEAR'});channels.append({'sampler':len(samplers)-1,'target':{'node':i,'path':prop}})
        anim.append({'name':name,'samplers':samplers,'channels':channels,'extras':{'bob_once':name=='Action'}})
    im=Image.new('RGB',(len(palette)*32,32));from PIL import ImageColor
    for i,c in enumerate(palette):im.paste(ImageColor.getrgb(c),(i*32,0,(i+1)*32,32))
    bio=io.BytesIO();im.save(bio,format='PNG');d={'asset':{'version':'2.0','generator':'Bob V4 original synthetic humanoid','copyright':'Original synthetic Bob test asset; CC0-1.0','extras':{'bob_license':'CC0-1.0'}},'scene':0,'scenes':[{'nodes':[0,len(j)]}],'nodes':nodes,'meshes':[{'primitives':[{'attributes':{'POSITION':pa,'TEXCOORD_0':ua,'JOINTS_0':ja,'WEIGHTS_0':wa},'indices':fa,'material':0}]}],'skins':[{'joints':list(range(len(j))),'inverseBindMatrices':iba,'skeleton':0}],'animations':anim,'materials':[{'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.85}}],'textures':[{'source':0}],'images':[{'uri':'data:image/png;base64,'+base64.b64encode(bio.getvalue()).decode()}],'buffers':[{'byteLength':len(buf),'uri':'data:application/octet-stream;base64,'+base64.b64encode(buf).decode()}],'bufferViews':views,'accessors':access};Path(path).write_text(json.dumps(d,separators=(',',':')));print(path,len(v),'vertices',len(f),'triangles',len(j),'joints')
if __name__=='__main__':
    import argparse;p=argparse.ArgumentParser();p.add_argument('output');p.add_argument('--keeper',action='store_true');a=p.parse_args();gltf(a.output,a.keeper)
