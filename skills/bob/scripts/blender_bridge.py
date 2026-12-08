#!/usr/bin/env python3
"""Optional Blender 4.x adapter. Baked shape-key motion, not armature recreation. Run inside Blender."""
import sys,json,base64,math,tempfile
from pathlib import Path
import bpy
from mathutils import Vector
import numpy as np

def xyz(v):return (float(v[0]),-float(v[2]),float(v[1]))
def mat(name,rgba):
    m=bpy.data.materials.new(name);m.diffuse_color=rgba;m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgba;return m

def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))+(1,)
def main():
    scene_path,mesh_path,out=sys.argv[sys.argv.index('--')+1:];s=json.loads(Path(scene_path).read_text());m=json.loads(Path(mesh_path).read_text());bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene;scene.render.fps=s['fps'];scene.frame_start=0;scene.frame_end=round(s['duration']*s['fps'])-1;scene.render.resolution_x=1280;scene.render.resolution_y=720;scene.render.resolution_percentage=100;scene.render.engine='BLENDER_EEVEE_NEXT';scene.world=bpy.data.worlds.new('Bob sky');scene.world.color=(.35,.38,.4)
    decoded={k:np.frombuffer(base64.b64decode(v['frames']),dtype='<f4').reshape(v['count'],-1,3) for k,v in m['clips'].items()};faces=np.array(m['indices']).reshape(-1,3).tolist();uv=np.array(m['uv']).reshape(-1,2)
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'texture.png';path.write_bytes(base64.b64decode(m['texture'].split(',',1)[1]));im=bpy.data.images.load(str(path));im.pack()
        for e in s['entities']:
            if e['kind']!='actor':continue
            mesh=bpy.data.meshes.new(e['name']+' Mesh');mesh.from_pydata([xyz(v) for v in np.array(m['rest']).reshape(-1,3)],[],faces);mesh.update();obj=bpy.data.objects.new(e['name'],mesh);scene.collection.objects.link(obj);uvlayer=mesh.uv_layers.new();
            for loop in mesh.loops:uvlayer.data[loop.index].uv=(float(uv[loop.vertex_index,0]),float(1-uv[loop.vertex_index,1]))
            mt=mat(e['name']+' texture',rgb(e['color']));node=mt.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;mt.node_tree.links.new(node.outputs['Color'],mt.node_tree.nodes.get('Principled BSDF').inputs['Base Color']);mesh.materials.append(mt);obj.rotation_euler[2]=math.radians(e['yaw']);obj.scale=(e['scale'],)*3;obj['master_rest_height_m']=e['master_scale'];obj['source_asset']=m['source_name'];obj.shape_key_add(name='Basis')
            keys=e.get('motion',[{'time':0,'position':e['position']}]);
            for k in keys:obj.location=xyz(k['position']);obj.keyframe_insert('location',frame=round(k['time']*s['fps']))
            # One absolute sampled pose per frame via shape keys. Slow for long scenes; benchmark only.
            for frame in range(scene.frame_start,scene.frame_end+1):
                t=frame/s['fps'];stop=e.get('stop',1e9);clip='Survey' if t>=stop else e['clip'];tt=t-stop if t>=stop else t;c=m['clips'][clip];f=tt%c['duration']/c['duration']*(c['count']-1);a=int(f);b=min(a+1,c['count']-1);vs=decoded[clip][a]*(1-(f-a))+decoded[clip][b]*(f-a);key=obj.shape_key_add(name='pose_%04d'%frame);key.data.foreach_set('co',np.array([xyz(v) for v in vs],dtype=np.float32).ravel());key.value=0;key.keyframe_insert('value',frame=frame-1);key.value=1;key.keyframe_insert('value',frame=frame);key.value=0;key.keyframe_insert('value',frame=frame+1)
    def cube(name,p,sz,color):
        bpy.ops.mesh.primitive_cube_add(size=1,location=xyz(p));o=bpy.context.object;o.name=name;o.dimensions=(sz[0],sz[2],sz[1]);o.data.materials.append(mat(name,color));return o
    cube('Ground',[0,-.12,0],[44,.2,44],(.29,.4,.28,1));cube('Trail',[0,-.015,0],[44,.03,3.1],(.56,.44,.28,1))
    for e in s['entities']:
        p=e['position'];k=e['scale'];c=rgb(e['color'])
        if e['kind']=='tree':
            bpy.ops.mesh.primitive_cylinder_add(vertices=9,radius=.15*k,depth=3.7*k,location=xyz([p[0],p[1]+1.85*k,p[2]]));bpy.context.object.data.materials.append(mat(e['name']+' trunk',(.3,.2,.12,1)))
            for j in range(4):
                h=1.65*k;bpy.ops.mesh.primitive_cone_add(vertices=11,radius1=(1.1-j*.17)*k,depth=h,location=xyz([p[0],p[1]+(.8+j*.68)*k+h/2,p[2]]));bpy.context.object.data.materials.append(mat(e['name']+' foliage',c))
        elif e['kind']=='rock':
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=k,location=xyz([p[0],p[1]+.25*k,p[2]]));o=bpy.context.object;o.name=e['name'];o.scale=(.7,.5,.4);o.data.materials.append(mat(e['name'],c))
    for sh in s['shots']:
        data=bpy.data.cameras.new(sh['name']);cam=bpy.data.objects.new(sh['name'],data);scene.collection.objects.link(cam);cam.location=xyz(sh['position']);cam.rotation_euler=(Vector(xyz(sh['target']))-cam.location).to_track_quat('-Z','Y').to_euler();data.lens=sh['lens'];data.sensor_width=36;marker=scene.timeline_markers.new(sh['name'],frame=round(sh['start']*s['fps']));marker.camera=cam
        if scene.camera is None:scene.camera=cam
    for name,p,energy in [('Key',[1,14,6],2200),('Fill',[4,8,-6],1100)]:
        data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=5;obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.location=xyz(p);obj.rotation_euler=(-obj.location).to_track_quat('-Z','Y').to_euler()
    scene.frame_set(0);bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()))
if __name__=='__main__':main()
