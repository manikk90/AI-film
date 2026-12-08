#!/usr/bin/env python3
"""Validate Bob scene data and embed it in a portable HTML file."""
import argparse,json,math,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def require(ok,msg):
    if not ok: raise ValueError(msg)
def vec(v): return isinstance(v,list) and len(v)==3 and all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in v)
def cam(c): return isinstance(c,dict) and vec(c.get('position')) and vec(c.get('target')) and c['position']!=c['target'] and isinstance(c.get('lens'),(int,float)) and 8<=c['lens']<=200

def validate(d):
    require(d.get('schema')=='bob.scene/1','schema must be bob.scene/1')
    for k in ['title','source','duration','fps','entities','shots','beats','assumptions']: require(k in d,'missing '+k)
    dur=d['duration']; require(isinstance(dur,(int,float)) and math.isfinite(dur) and dur>0,'duration'); require(isinstance(d['fps'],int) and 1<=d['fps']<=120,'fps')
    ids=set()
    for e in d['entities']:
        require(isinstance(e.get('id'),str) and e['id'] not in ids,'duplicate/missing entity id'); ids.add(e['id'])
        require(e.get('shape') in ['actor','box','sphere','cylinder','cone','group','mesh'],'unsupported shape')
        for k in ['position','rotation','scale','size']: require(vec(e.get(k)) and (k not in ['scale','size'] or min(e[k])>0),e['id']+' '+k)
        for k in ['master_scale','master_size']:
            if k in e: require(vec(e[k]) and min(e[k])>0,e['id']+' '+k)
        require(bool(re.fullmatch(r'#[0-9a-fA-F]{6}',e.get('color',''))),'color')
        prev=-1
        for f in e.get('keyframes',[]):
            require(isinstance(f.get('time'),(int,float)) and prev<f['time']<=dur and f['time']>=0,'keyframe time');prev=f['time']
            require(vec(f.get('position')) and vec(f.get('rotation')),'keyframe transform')
    prev=0; seen=set()
    for s in d['shots']:
        require(s.get('id') and s['id'] not in seen,'shot id');seen.add(s['id'])
        require(abs(s['start']-prev)<1e-6 and s['end']>s['start'] and s['end']<=dur,'shot ranges must be contiguous');prev=s['end']
        require(cam(s.get('camera')),'camera')
        if 'end_camera' in s:require(cam(s['end_camera']),'end camera')
    require(abs(prev-dur)<1e-6,'shots must cover scene')
    return d

def main():
    p=argparse.ArgumentParser();p.add_argument('scene',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    d=validate(json.loads(a.scene.read_text())); tpl=(ROOT/'assets/studio.html').read_text(); marker='/*BOB_SCENE*/null';require(tpl.count(marker)==1,'template marker missing')
    payload=json.dumps(d,ensure_ascii=False,allow_nan=False).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(tpl.replace(marker,'/*BOB_SCENE*/'+payload));print(f'Built {a.out} ({len(d["entities"])} entities, {len(d["shots"])} shots)')
if __name__=='__main__':main()
