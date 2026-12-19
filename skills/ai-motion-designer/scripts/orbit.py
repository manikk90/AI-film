"""Run only via a fresh background Blender process. Pass a new output directory after --."""
import bpy as b, sys, math
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True,exist_ok=False)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.use_denoising=False
s.cycles.max_bounces=3
s.cycles.seed=7
s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage=640,360,100
s.render.fps,s.frame_start,s.frame_end=24,1,48
s.render.image_settings.file_format='PNG'
s.world=b.data.worlds.new('Ink')
s.world.color=(.005,.009,.024)
b.ops.object.camera_add(location=(0,0,10))
s.camera=b.context.object
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=8.3
for pos,color,power in [((-3,3,4),(1,.9,.74),580),((3,-2,2),(.28,.61,1),410),((0,3,-3),(1,.34,.09),600)]:
 b.ops.object.light_add(type='AREA',location=pos)
 o=b.context.object
 o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
 o.data.energy,o.data.color,o.data.size=power,color,3
def finish(name,color,metal):
 o=b.context.object
 o.name=name
 m=b.data.materials.new(name)
 m.diffuse_color=(*color,1)
 m.metallic,m.roughness=metal,.24
 o.data.materials.append(m)
 b.ops.object.shade_smooth()
 return o
b.ops.mesh.primitive_uv_sphere_add(radius=.55,segments=64,ring_count=32)
finish('Sun',(1,.22,.025),.47)
for i in range(4):
 b.ops.mesh.primitive_torus_add(major_segments=128,minor_segments=32,major_radius=.86+i*.34,minor_radius=.105-i*.015)
 ring=finish('Orbit %d'%i,[(.94,.51,.13),(.24,.58,.84)][i%2],.78)
 for frame,angle in [(1,0),(10+i*3,1.2),(25+i*3,2.18),(39+i*2,math.pi)]:
  ring.rotation_euler=(angle*(-1)**i,0,i*.83)
  ring.keyframe_insert(data_path='rotation_euler',frame=frame)
s.frame_set(1)
s.render.filepath='//frames/f_'
b.ops.wm.save_as_mainfile(filepath=str(out/'Orbit.blend'))
b.ops.render.render(animation=True)
