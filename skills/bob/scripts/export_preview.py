#!/usr/bin/env python3
"""Frame-exact offline render and optional audio mux. No paid services."""
import argparse,base64,shutil,subprocess,tempfile,math
from pathlib import Path
from playwright.sync_api import sync_playwright

def export(html,out,fps,width=800,height=450,start=0,end=None,audio=None):
    if not (1<=fps<=120 and 2<=width<=3840 and 2<=height<=2160 and width%2==height%2==0):raise ValueError('Invalid output settings')
    if abs(width/height-16/9)>1e-6:raise ValueError('Offline renderer currently requires 16:9')
    if audio and not Path(audio).is_file():raise ValueError('Missing audio source')
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        chromium=shutil.which('chromium') or shutil.which('chromium-browser'); kw={'executable_path':chromium} if chromium else {};browser=pw.chromium.launch(headless=True,args=['--no-sandbox'],**kw)
        try:
            page=browser.new_page();page.set_content(Path(html).read_text(),wait_until='load');page.wait_for_function('window.bobReady===true');page.locator('#names').uncheck();s=page.evaluate('({fps:bobScene.fps,duration:bobScene.duration})');end=s['duration'] if end is None else end
            if not (math.isfinite(start) and math.isfinite(end) and 0<=start<end<=s['duration'] and s['fps']%fps==0 and abs(start*fps-round(start*fps))<1e-6 and abs(end*fps-round(end*fps))<1e-6):raise ValueError('Range and output FPS must align with source frames')
            page.evaluate('([w,h])=>resizePreview(w,h)',[width,height]);page.locator('#fit').click()
            for n in range(round((end-start)*fps)):
                data=page.evaluate('(f)=>{bobSetFrame(f);return document.getElementById("c").toDataURL("image/png")}',round(start*s['fps'])+n*s['fps']//fps);(Path(tmp)/f'{n:05d}.png').write_bytes(base64.b64decode(data.split(',',1)[1]))
        finally:browser.close()
        args=['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate',str(fps),'-i',str(Path(tmp)/'%05d.png')]
        if audio:args+=['-ss',str(start),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-af','apad','-c:a','aac','-t',str(end-start)]
        else:args+=['-an']
        subprocess.run(args+['-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('html');p.add_argument('out');p.add_argument('--fps',type=int,default=12);p.add_argument('--width',type=int,default=800);p.add_argument('--height',type=int,default=450);p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float);p.add_argument('--audio');a=p.parse_args();export(a.html,a.out,a.fps,a.width,a.height,a.start,a.end,a.audio)
