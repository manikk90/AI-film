"""Render a Material Maker weave function, with numerical parity check."""
from pathlib import Path
import numpy as np,json
from PIL import Image
folder=Path(__file__).resolve().parent
node=json.loads((folder/'weave.mmg').read_text())
n=512
y,x=(np.indices((n,n))+.5)/n
x*=12;y*=12
def strand(x,y):
 return (.5+.5*np.sin(3.1415926*(x+np.floor(y))))*(abs(y%1-.5)<=.45)
h=np.maximum(strand(x,y),strand(y+1,x))
try:
 import moderngl as m
 ctx=m.create_standalone_context(backend="egl")
 target=ctx.simple_framebuffer((n,n),components=1,dtype="f4")
 target.use()
 prog=ctx.program(vertex_shader="""#version 330
 void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}""",
 fragment_shader="#version 330\n"+'\n'.join(node['shader_model']['global'])+"""
 out float pixel;
 void main(){pixel=oldweave(gl_FragCoord.xy/512.,vec2(12.),.9);}""")
 ctx.vertex_array(prog,[]).render(vertices=3)
 gl=np.frombuffer(target.read(components=1,dtype='f4'),np.float32).reshape(n,n)
 print(ctx.info['GL_RENDERER'],abs(gl-h).max())
 assert abs(gl-h).max()<.0001
 h=gl
except Exception as e:
 if isinstance(e,AssertionError):raise
 print('CPU equation fallback',str(e))
def save(name,a):Image.fromarray(np.rint(np.clip(a,0,1)*255).astype('uint8')).save(folder/(name+'.png'))
save('height',h)
dy,dx=[(np.roll(h,-1,i)-np.roll(h,1,i))*3.2 for i in (0,1)]
norm=np.stack([-dx,dy,np.ones_like(h)],axis=-1)
norm/=np.linalg.norm(norm,axis=-1,keepdims=True)
save('normal',.5+.5*norm)
save('roughness',.72-.34*h)
albedo=np.where(((x%1-.5)**2>(y%1-.5)**2)[...,None],[.48,.21,.04],[.16,.046,.017])*(.34+.66*h[...,None])
save('basecolor',np.sqrt(albedo))
l=np.array([-.6,.63,.49]);l/=np.linalg.norm(l)
half=l+[0,0,1];half/=np.linalg.norm(half)
save('weave',np.sqrt(albedo*(.12+1.75*np.maximum(0,norm@l)[...,None])+.3*np.maximum(0,norm@half)[...,None]**21))
