import asyncio,sys,json
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
 async with stdio_client(StdioServerParameters(command=sys.executable,args=['headless.py'])) as (r,w):
  async with ClientSession(r,w) as c:
   await c.initialize()
   for index,(op,params) in enumerate([('get_scene_info',{}),('add_cube',dict(name='LampMark',x=3,z=1)),('get_scene_info',{}),('save_test_scene',{})]):
    ans=await c.call_tool(op,params)
    s=ans.content[0].text
    print(op,s,flush=True)
    assert not ans.isError and ('LampMark' in s)==(index>0)
    assert 'success' in s
asyncio.run(asyncio.wait_for(main(),100))
