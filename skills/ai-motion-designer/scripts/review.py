"""Sample a CFR shot or master. Inspect generated PNGs and play the source separately."""
import argparse, subprocess as sp, json, sys
from fractions import Fraction
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('media',type=Path)
p.add_argument('output',type=Path)
p.add_argument('--frames',type=int,required=True)
p.add_argument('--fps',type=Fraction,required=True)
p.add_argument('--size',required=True,help='WIDTHxHEIGHT')
p.add_argument('--audio',action='store_true')
p.add_argument('--cuts',type=int,nargs='*',default=[],help='first frame of next shot, zero based')
a=p.parse_args()
src=str(a.media.resolve())
def run(*args):
 return sp.check_output(args,text=True)
streams=json.loads(run('ffprobe','-v','error','-count_frames','-show_streams','-of','json',src))['streams']
v=next(x for x in streams if x['codec_type']=='video' and not x['disposition'].get('attached_pic'))
fps=Fraction(v['avg_frame_rate'])
n=int(v['nb_read_frames'])
size=f"{v['width']}x{v['height']}"
aud=[x['codec_name'] for x in streams if x['codec_type']=='audio']
errors=[]
if fps!=a.fps: errors.append('fps')
if size!=a.size: errors.append('size')
if n!=a.frames: errors.append('frames')
if a.audio and not aud: errors.append('missing audio')
if any(c<=0 or c>=n for c in a.cuts): errors.append('cut outside video')
if fps<=0 or n<1: sys.exit('Invalid timeline')
a.output.mkdir(parents=True,exist_ok=False)
idx={0,n//2,n-1}
idx.update(round(i*fps/2) for i in range(1,int(2*n/fps)+1))
idx.update(f for c in a.cuts for f in (c-1,c))
idx=sorted(f for f in idx if 0<=f<n)
# Split large reviews into reels before the filter exceeds command length limits.
expr='+'.join('eq(n\\,%d)'%i for i in idx)
sp.check_call(['ffmpeg','-v','error','-xerror','-i',src,'-map',f"0:{v['index']}",'-vf','select='+expr,'-fps_mode','passthrough','-start_number','0',str(a.output/'sample-%05d.png')])
if len(list(a.output.glob('sample-*.png')))!=len(idx): errors.append('incomplete samples')
report=dict(size=size,fps=str(fps),frames=n,codec=v['codec_name'],pixel_format=v['pix_fmt'],audio=aud,errors=errors,visual_review='pending',samples=[dict(file=f'sample-{j:05}.png',frame=i,seconds=round(i/float(fps),5)) for j,i in enumerate(idx)])
(a.output/'review.json').write_text(json.dumps(report,indent=2))
print(size,fps,n,aud,errors,len(idx),'samples')
sys.exit(int(bool(errors)))
