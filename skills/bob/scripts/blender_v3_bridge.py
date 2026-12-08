#!/usr/bin/env python3
"""V3 compiled scene -> Blender 4.x baked scene. Requires Blender; NOT runtime verified here.
The original glTF rig stays separate. Shape keys reproduce sampled mesh geometry, not an editable armature.
Run: blender -b --python scripts/blender_v3_bridge.py -- compiled.html out.blend
"""
import sys,json,math,base64,tempfile
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector

def xyz(v):return (float(v[0]),-float(v[2]),float(v[1]))
def rgb(h):return tuple(int(h[i:i+2],16)/255 for i in (1,3,5))
def mat(name,c,texture=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1);nodes=m.node_tree.nodes;bs=nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1)
    if texture:
        tex=nodes.new('ShaderNodeTexImage');tex.image=texture;mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*c,1);m.node_tree.links.new(tex.outputs['Color'],mix.inputs[1]);m.node_tree.links.new(mix.outputs['Color'],bs.inputs['Base Color'])
    return m

def mesh_obj(name,vertices,indices,collection,material):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata([xyz(v) for v in np.asarray(vertices).reshape(-1,3)],[],np.asarray(indices).reshape(-1,3).tolist());mesh.update();o=bpy.data.objects.new(name,mesh);collection.objects.link(o);mesh.materials.append(material);return o

def linear(obj):
    # API differs across Blender releases; keep explicit version requirement.
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'

def main(html,out,cache=None):
    q=json.JSONDecoder().raw_decode(Path(html).read_text().split('const DATA=/*BOB_V2*/',1)[1])[0];s=q['scene'];assets=q['assets'];n=round(s['duration']*s['fps']);
    evaluated=np.load(cache,allow_pickle=False) if cache else None
    if evaluated is None and any(e.get('pose') or e.get('attachment') for e in s['entities']):raise ValueError('Use prepare_blender_job.py for V4 edited rigs and attachments')
    if n>600:raise ValueError('Baked shape-key benchmark limited to 600 frames; split longer scenes or use native rigs.')
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE_NEXT';sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100;sc.render.fps=s['fps'];sc.frame_start=0;sc.frame_end=n-1;sc.unit_settings.system='METRIC';sc.world=bpy.data.worlds.new('Bob world');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=tuple(x/255 for x in s['lighting']['sky_top'])+(1,);bg.inputs[1].default_value=s['lighting']['ambient']
    def coll(name):c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
    ac,ec,cc,lc=[coll(x) for x in ('Actors','Environment and props','Shot cameras','Lighting')]
    world=s['world'];ex=world['extent'];half=world['path_width']/2
    if world['enabled']:
        for name,z0,z1,c in [('Ground L',-ex,-half,world['ground_color']),('Path',-half,half,world['path_color']),('Ground R',half,ex,world['ground_color'])]:
            if z1>z0:mesh_obj(name,[[-ex,-.025,z0],[ex,-.025,z0],[ex,-.025,z1],[-ex,-.025,z1]],[0,2,1,0,3,2],ec,mat(name,rgb(c)))
    with tempfile.TemporaryDirectory() as td:
        textures={};decoded={}
        for aid,a in assets.items():
            if a['kind']=='skinned':
                fp=Path(td)/(aid+'.png');fp.write_bytes(base64.b64decode(a['texture'].split(',',1)[1]));im=bpy.data.images.load(str(fp));im.pack();textures[aid]=im;decoded[aid]={k:np.frombuffer(base64.b64decode(c['frames']),dtype='<f4').reshape(c['count'],-1,3) for k,c in a['clips'].items()}
        for e in s['entities']:
            a=assets[e['asset_id']];is_actor=a['kind']=='skinned';root=bpy.data.objects.new(e['name'],None);(ac if is_actor else ec).objects.link(root);root.location=xyz(e['position']);root.scale=(e['scale'],)*3;root.rotation_euler[2]=math.radians(e['yaw']);root['bob_id']=e['id'];root['asset_id']=e['asset_id'];root['asset_version']=e['asset_version'];root['master_scale']=e.get('master_scale',e['scale'])
            if evaluated is not None:
                for f,p in enumerate(evaluated[e['id']+'__location']):root.location=xyz(p);root.keyframe_insert(data_path='location',frame=f)
            else:
                for k in e.get('motion',[]):root.location=xyz(k['position']);root.keyframe_insert(data_path='location',frame=round(k['time']*s['fps']))
            linear(root)
            if not is_actor:
                for j,part in enumerate(a['parts']):
                    name=e['name']+' part '+str(j);color=tuple(x*y for x,y in zip(rgb(part['color']),rgb(e['color'])));o=mesh_obj(name,part['vertices'],part['indices'],ec,mat(name,color));o.parent=root
                continue
            o=mesh_obj(e['name']+' baked skin',a['rest'],a['indices'],ac,mat(e['name'],rgb(e['color']),textures[e['asset_id']]));o.parent=root;uv=np.asarray(a['uv']).reshape(-1,2);layer=o.data.uv_layers.new()
            for loop in o.data.loops:layer.data[loop.index].uv=(float(uv[loop.vertex_index,0]),float(1-uv[loop.vertex_index,1]))
            o.shape_key_add(name='Basis');
            for f in range(n):
                t=f/s['fps'];stopped='Survey' in a['clips'] and t>=e.get('stop',1e9);clip='Survey' if stopped else e['clip'];tt=t-e['stop'] if stopped else t;c=a['clips'][clip];u=tt%c['duration']/c['duration']*(c['count']-1);i=int(u);j=min(i+1,c['count']-1);raw=decoded[e['asset_id']][clip];v=evaluated[e['id']+'__vertices'][f] if evaluated is not None else raw[i]*(1-u+i)+raw[j]*(u-i);key=o.shape_key_add(name='frame_%04d'%f);key.data.foreach_set('co',np.asarray([xyz(x) for x in v],dtype=np.float32).ravel());
                for k,val in [(f-1,0),(f,1),(f+1,0)]:key.value=val;key.keyframe_insert(data_path='value',frame=k)
        for sh in s['shots']:
            data=bpy.data.cameras.new(sh['name']);o=bpy.data.objects.new(sh['name'],data);cc.objects.link(o);data.sensor_width=36;data.sensor_fit='HORIZONTAL';o.rotation_mode='QUATERNION';
            # Bake camera every source frame using exact same linear interpolation as browser.
            start,end=round(sh['start']*s['fps']),round(sh['end']*s['fps']);last=sh.get('end_camera',sh)
            for f in range(start,end):
                u=(f-start)/(end-start);p=np.asarray(sh['position'])*(1-u)+np.asarray(last['position'])*u;t=np.asarray(sh['target'])*(1-u)+np.asarray(last['target'])*u;o.location=xyz(p);o.rotation_quaternion=(Vector(xyz(t))-o.location).to_track_quat('-Z','Y');data.lens=sh['lens']*(1-u)+last['lens']*u;o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_quaternion',frame=f);data.keyframe_insert(data_path='lens',frame=f)
            marker=sc.timeline_markers.new(sh['name'],frame=start);marker.camera=o
            if sc.camera is None:sc.camera=o
        ld=bpy.data.lights.new('Sun','SUN');ld.energy=s['lighting']['intensity']*3;ld.angle=.12;lo=bpy.data.objects.new('Sun',ld);lc.objects.link(lo);lo.rotation_euler=(-Vector(xyz(s['lighting']['direction']))).to_track_quat('-Z','Y').to_euler();sc.frame_set(0);bpy.ops.wm.save_as_mainfile(filepath=str(Path(out).resolve()))
if __name__=='__main__':main(*sys.argv[sys.argv.index('--')+1:])
