"""One private Blender subprocess per stdio MCP session. No open ports or eval."""
import sys,json,os
from pathlib import Path
if 'bpy' in sys.modules or 'blender' in Path(sys.executable).name:
 import bpy
 bpy.ops.preferences.addon_enable(module='blender_mcp')
 import blender_mcp
 engine=blender_mcp.BlenderMCPServer()
 for line in sys.stdin:
  try:
   req=json.loads(line)
   if req['op']=='cube':
    bpy.ops.mesh.primitive_cube_add(size=req['size'],location=req['xyz'])
    bpy.context.object.name=req['name']
   elif req['op']=='save':
    dst=Path.cwd()/'studio-check.blend'
    if dst.exists():raise ValueError('Choose a fresh project directory')
    bpy.ops.wm.save_as_mainfile(filepath=str(dst))
   elif req['op']!='read':raise ValueError('Unknown operation')
   res=engine.execute_command({'type':'get_scene_info','params':{}})
  except Exception as ex:res={'error':str(ex)}
  print('@RESULT '+json.dumps(res),flush=True)
else:
 import subprocess,threading
 from mcp.server.fastmcp import FastMCP
 app=FastMCP('Local Blender Studio')
 lock=threading.Lock()
 child=None
 def call(**req):
  global child
  with lock:
   if child is None:
    child=subprocess.Popen(['blender','-b','--factory-startup','--disable-autoexec','-P',str(Path(__file__).resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
   child.stdin.write(json.dumps(req)+'\n');child.stdin.flush()
   for line in child.stdout:
    if line.startswith('@RESULT '):return json.loads(line[8:])
   raise RuntimeError('Blender stopped')
 @app.tool()
 def get_scene_info()->dict:
  """Read the live scene through the installed Blender MCP add-on."""
  return call(op='read')
 @app.tool()
 def add_cube(name:str,x:float=0,y:float=0,z:float=0,size:float=1)->dict:
  """Add a named metric blocking mesh in this isolated scene."""
  if not 0<size<=10000:raise ValueError('Invalid size')
  return call(op='cube',name=name,size=size,xyz=[x,y,z])
 @app.tool()
 def save_test_scene()->dict:
  """Save studio-check.blend once in a fresh working directory."""
  return call(op='save')
 if __name__=='__main__':
  try:app.run()
  finally:
   if child:
    child.stdin.close();child.wait(timeout=20)
