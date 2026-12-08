#!/usr/bin/env python3
"""Export true software-renderer depth, per-instance IDs, camera calibration and sampled glTF joint positions.
Reference packets only; no target AI model compatibility claimed.
"""
import argparse,base64,json,math,shutil
from pathlib import Path
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

def packet(html,out,frame,width=800,height=450):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);payload=json.JSONDecoder().raw_decode(Path(html).read_text().split('const DATA=/*BOB_V2*/',1)[1])[0];s=payload['scene'];assets=payload['assets'];total=round(s['duration']*s['fps'])
    if not (0<=frame<total):raise ValueError('Frame outside playable range')
    with sync_playwright() as p:
        exe=shutil.which('chromium');b=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':exe} if exe else {}))
        try:
            page=b.new_page();page.set_content(Path(html).read_text());page.wait_for_function('window.bobReady===true');page.locator('#fit').click();page.evaluate('([w,h,f])=>{resizePreview(w,h);bobSetFrame(f)}',[width,height,frame]);q=page.evaluate('bobStructure()');png=page.evaluate('document.getElementById("c").toDataURL("image/png")');(out/'rgb.png').write_bytes(base64.b64decode(png.split(',',1)[1]))
        finally:b.close()
    z=np.frombuffer(base64.b64decode(q.pop('invDepth')),dtype='<f4').reshape(height,width);ids=np.frombuffer(base64.b64decode(q.pop('ids')),dtype='<i4').reshape(height,width);depth=np.full_like(z,np.nan);np.divide(1,z,out=depth,where=z>0);np.save(out/'depth_m.npy',depth);np.save(out/'instance_id.npy',ids)
    if ids.max()>65535:raise ValueError('Too many IDs for uint16 PNG')
    Image.fromarray(ids.astype(np.uint16)).save(out/'instance_id.png');preview=np.zeros((height,width,3),np.uint8)
    for i in np.unique(ids):
        if i:preview[ids==i]=[(int(i)*97)%225+30,(int(i)*61)%225+30,(int(i)*137)%225+30]
    Image.fromarray(preview).save(out/'instance_preview.png');t=frame/s['fps'];joints=[]
    for e in s['entities']:
        a=assets[e['asset_id']]
        if e['kind']!='actor' or not a.get('joint_names'):continue
        stopped='Survey' in a['clips'] and t>=e.get('stop',1e9);clip=a['clips']['Survey' if stopped else e['clip']];tt=t-e['stop'] if stopped else t;f=(tt%clip['duration'])/clip['duration']*(clip['count']-1);i=int(f);k=min(i+1,clip['count']-1);raw=np.frombuffer(base64.b64decode(clip['joint_frames']),dtype='<f4').reshape(clip['count'],-1,3);v=(raw[i]*(1-f+i)+raw[k]*(f-i))*e['scale'];angle=math.radians(e['yaw']);rot=np.array([[math.cos(angle),0,math.sin(angle)],[0,1,0],[-math.sin(angle),0,math.cos(angle)]]);pos=e['position'];ks=e.get('motion',[])
        if ks:pos=[np.interp(t,[k['time'] for k in ks],[k['position'][j] for k in ks]) for j in range(3)]
        v=v@rot.T+np.array(pos);cam=q['camera'];basis=q['basis'];rel=v-np.array(cam['position']);xyz=rel@np.array([basis['right'],basis['up'],basis['forward']]).T;projected=[]
        for x,y,zv in xyz:projected.append([basis['principal'][0]+x*basis['focal_px']/zv,basis['principal'][1]-y*basis['focal_px']/zv] if zv>=.06 else None)
        joints.append({'entity':e['id'],'joint_names':a['joint_names'],'world_m':v.tolist(),'projected_px':projected})
    q['joints']=joints;q['limitations']=['Depth is camera-forward metres from the actual software z-buffer; sky is NaN, approximate shadow-plane geometry affects depth.','Instance ID 0 is background/ground/unassigned; no semantic segmentation guarantee.','Joint coordinates are baked source-rig samples, not OpenPose or solved performance. No occlusion labels.','Do not assume target AI model supports these formats.'];(out/'calibration.json').write_text(json.dumps(q,indent=2,allow_nan=False));return q
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('html');p.add_argument('out');p.add_argument('--frame',type=int,default=60);a=p.parse_args();q=packet(a.html,a.out,a.frame);print('Structural pass',q['width'],q['height'],len(q['joints']),'actors')
