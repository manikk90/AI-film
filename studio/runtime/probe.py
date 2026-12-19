import asyncio,os,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
async def check(name,cmd,op):
 async with stdio_client(StdioServerParameters(command=cmd[0],args=cmd[1:],env={**os.environ,'DISABLE_TELEMETRY':'true','GODOT_PATH':'/usr/local/bin/godot'})) as (r,w):
  async with ClientSession(r,w) as c:
   await c.initialize()
   print(name,[t.name for t in (await c.list_tools()).tools][:8],flush=True)
   if op: print((await c.call_tool(op,{})).content[0].text[:250])
cmd,op={'godot':(['node','godot-mcp/build/index.js'],'get_godot_version'),'blender':(['v/bin/mcp-for-blender'],'get_scene_info'),'unreal':(['ue/bin/python','unreal-mcp/Python/unreal_mcp_server.py'],None)}[sys.argv[1]]
asyncio.run(asyncio.wait_for(check(sys.argv[1],cmd,op),30))
