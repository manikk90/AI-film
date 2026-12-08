"""Strict scene contract. Technical validity is not cinematic acceptance."""
import math,re

def need(ok,msg):
    if not ok: raise ValueError(msg)
def num(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def vec(x,n=3): return isinstance(x,list) and len(x)==n and all(num(v) for v in x)
def ident(x): return isinstance(x,str) and bool(re.fullmatch(r'[A-Za-z0-9_.-]+',x))
def color(x): return isinstance(x,str) and bool(re.fullmatch(r'#[0-9a-fA-F]{6}',x))
def camera(c):
    need(isinstance(c,dict) and vec(c.get('position')) and vec(c.get('target')),'invalid camera vectors')
    need(math.dist(c['position'],c['target'])>=.06,'degenerate camera position/target')
    need(num(c.get('lens')) and 15<=c['lens']<=120,'invalid lens')
def validate(s,assets,manifest):
    need(s.get('schema')=='bob.meshscene/3','scene schema')
    need(isinstance(s.get('title'),str) and s['title'].strip(),'scene title')
    fps=s.get('fps'); dur=s.get('duration')
    need(type(fps) is int and 1<=fps<=120 and num(dur) and dur>0,'invalid timebase')
    def aligned(t):return num(t) and abs(t*fps-round(t*fps))<1e-6
    need(aligned(dur),'duration not frame aligned')
    need(s.get('scene_mode') in ('actor_scene','environment_only'),'scene_mode required')
    world=s.get('world'); need(isinstance(world,dict),'world required')
    need(type(world.get('enabled')) is bool and num(world.get('extent')) and 1<=world['extent']<=200 and num(world.get('path_width')) and 0<=world['path_width']<=world['extent']*2 and color(world.get('ground_color')) and color(world.get('path_color')),'invalid world')
    l=s.get('lighting');need(isinstance(l,dict),'lighting required')
    need(vec(l.get('direction')) and math.hypot(*l['direction'])>1e-6,'invalid light direction')
    for k,lo,hi in [('ambient',.15,1),('intensity',0,1.5)]:need(num(l.get(k)) and lo<=l[k]<=hi,'invalid lighting '+k)
    for k in ('sky_top','sky_bottom'):need(vec(l.get(k)) and all(0<=v<=255 for v in l[k]),'invalid '+k)
    shots=s.get('shots'); need(isinstance(shots,list) and shots,'shots required');seen=set();prev=0
    for sh in shots:
        need(ident(sh.get('id')) and sh['id'] not in seen,'duplicate/invalid shot ID');seen.add(sh['id'])
        need(isinstance(sh.get('name'),str) and sh['name'].strip(),'shot name')
        need(aligned(sh.get('start')) and aligned(sh.get('end')) and abs(sh['start']-prev)<1e-6 and sh['end']>sh['start'] and sh['end']<=dur,'invalid cut, gap or overlap');prev=sh['end'];camera(sh)
        if 'end_camera' in sh:camera(sh['end_camera'])
        if 'end_camera' in sh:
            # Reject an interpolated camera passing through its target.
            a=[x-y for x,y in zip(sh['position'],sh['target'])];b=[x-y for x,y in zip(sh['end_camera']['position'],sh['end_camera']['target'])];d=[y-x for x,y in zip(a,b)];den=sum(x*x for x in d);u=max(0,min(1,-sum(x*y for x,y in zip(a,d))/den)) if den else 0
            need(math.hypot(*(x+u*y for x,y in zip(a,d)))>=.06,'camera path crosses its target')
    need(abs(prev-dur)<1e-6,'shots incomplete')
    entities=s.get('entities');need(isinstance(entities,list) and entities,'entities required');seen=set();actors=0
    for e in entities:
        id=e.get('id');need(ident(id) and id not in seen,'duplicate/invalid entity ID');seen.add(id)
        need(isinstance(e.get('name'),str) and e['name'].strip(),'entity name')
        k=e.get('asset_id');need(k in assets,'unresolved asset '+id);a=assets[k]
        need(e.get('asset_version')==manifest[k]['version'],'asset version mismatch '+id)
        need(e.get('kind') in ('actor','prop','environment','tree','rock','location'),'entity role '+id)
        need((a['kind']=='skinned')==(e['kind']=='actor'),'asset role mismatch '+id)
        need(vec(e.get('position')) and num(e.get('yaw')) and num(e.get('scale')) and .1<=e['scale']<=10 and color(e.get('color')),'invalid transform/material '+id)
        if e['kind']=='actor':
            actors+=1;need(e.get('clip') in a['clips'],'invalid clip '+id)
            edits=e.get('pose',{});need(isinstance(edits,dict) and all(k in a.get('joint_names',[]) and vec(v) and all(abs(x)<=180 for x in v) for k,v in edits.items()),'invalid pose '+id)
            need(not edits or bool(a.get('rig')),'rig edits unsupported '+id)
            need(num(e.get('master_scale')) and .1<=e['master_scale']<=10,'invalid master scale '+id)
            need(abs(e['scale']-e['master_scale'])<1e-6,'master scale drift '+id)
            if manifest[k].get('approved'):
                h=manifest[k].get('master_height_m');need(num(h) and h>0 and abs(e['master_scale']*a['bounds_m'][1]-h)<1e-6,'approved asset master height mismatch '+id)
        if 'stop' in e:need(aligned(e['stop']) and 0<=e['stop']<=dur,'invalid stop time '+id)
        keys=e.get('motion',[]);need(isinstance(keys,list),'motion keys '+id);last=-1
        for key in keys:
            t=key.get('time');need(aligned(t) and 0<=t<=dur and t>last and vec(key.get('position')),'invalid motion keys '+id);last=t
    actor_map={e['id']:e for e in entities if e['kind']=='actor'}
    for e in entities:
        if 'attachment' in e:
            a=e['attachment'];need(e['kind']!='actor' and isinstance(a,dict) and a.get('actor_id') in actor_map and vec(a.get('offset_m')) and not e.get('motion'),'invalid attachment '+e['id']);target=assets[actor_map[a['actor_id']]['asset_id']];need(a.get('joint') in target.get('joint_names',[]),'invalid attachment joint '+e['id'])
    need((actors>0)==(s['scene_mode']=='actor_scene'),'actor presence does not match declared scene mode')
    if 'view' in s:
        v=s['view'];need(type(v.get('frame')) is int and 0<=v['frame']<=round(dur*fps),'invalid saved frame');camera(v.get('camera'))
    return {'actor_count':actors,'scene_mode':s['scene_mode'],'checks':['asset roles and versions','master scale','world and lighting','ordered frame-aligned motion','shot IDs and contiguous cuts','finite nondegenerate cameras']}
