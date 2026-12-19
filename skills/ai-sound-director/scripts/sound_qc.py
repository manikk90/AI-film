#!/usr/bin/env python3
"""Offline speech contract and technical audio probe. Never certifies listening quality."""
import argparse, json, math, re, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
MODELS=json.loads((ROOT/'assets/speech-model-registry.json').read_text())['models']

def audit(p):
    errors=[]; pending=[]
    profiles=p.get('voices',{}); model=p.get('model'); spec=MODELS.get(model)
    if not spec: pending.append('speech model support unverified')
    locked=p.get('locked_lines',[]); lines=p.get('lines',[])
    if not locked or not lines: errors.append('locked_lines and lines required')
    if [(x.get('id'),x.get('speaker'),x.get('text')) for x in locked]!=[(x.get('id'),x.get('speaker'),x.get('text')) for x in lines]: errors.append('locked transcript/order/speaker mismatch')
    if len({x.get('id') for x in lines})!=len(lines): errors.append('duplicate line id')
    def number(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
    duration=p.get('duration_s'); intervals=[]
    if not number(duration) or duration<=0: errors.append('invalid duration')
    for x in lines:
        i=x.get('id'); speaker=x.get('speaker'); v=profiles.get(speaker,{})
        if not i or not speaker or not isinstance(x.get('text'),str) or not x['text'].strip(): errors.append(f'{i}: missing line data')
        if not v.get('voice_id'): pending.append(f'{i}: voice not locked')
        if v.get('cloned') and not v.get('consent_evidence'): errors.append(f'{i}: clone consent missing')
        if v.get('model') and v['model']!=model: errors.append(f'{i}: voice model mismatch')
        a,b=x.get('start_s'),x.get('end_s')
        if not (number(a) and number(b) and number(duration) and 0<=a<b<=duration): errors.append(f'{i}: invalid timing')
        else: intervals.append((a,b,x))
        mode=x.get('mode','spoken'); tags=x.get('tags',[])
        if mode not in ('spoken','melodic_speech','sung','nonverbal'): errors.append(f'{i}: invalid mode')
        if not isinstance(tags,list) or not all(isinstance(t,str) for t in tags): errors.append(f'{i}: invalid tags'); tags=[]
        if tags and spec and spec.get('tags') is False: errors.append(f'{i}: inline tags unsupported for model')
        if any(t.strip('[]').lower() in ('running','standing','grinning','pacing','music','footsteps','punching') for t in tags): errors.append(f'{i}: visual/SFX tag in dry voice')
        if x.get('ssml_break_s') is not None:
            vbreak=x['ssml_break_s']; limit=spec.get('max_break_s') if spec else None
            if spec and spec.get('ssml_break') is False: errors.append(f'{i}: SSML unsupported')
            elif not number(vbreak) or vbreak<=0 or (limit and vbreak>limit): errors.append(f'{i}: invalid SSML break')
            elif not limit: pending.append(f'{i}: SSML support pending')
        if mode=='sung' and x.get('exact_melody') and x.get('route','tts')=='tts': errors.append(f'{i}: exact melody cannot be promised by TTS')
        if x.get('review')=='PASS' and not x.get('media_evidence_id'): errors.append(f'{i}: unsupported media PASS')
        if not x.get('media_evidence_id'): pending.append(f'{i}: audio review pending')
    for j,(a,b,x) in enumerate(intervals):
        for c,d,y in intervals[j+1:]:
            if max(a,c)<min(b,d) and (not x.get('overlap_id') or x.get('overlap_id')!=y.get('overlap_id') or x.get('speaker')==y.get('speaker')): errors.append(f"{x.get('id')}/{y.get('id')}: undeclared or same-speaker overlap")
    return {'contract':'FAIL' if errors else 'PASS_TEXT_ONLY','errors':errors,'pending':list(dict.fromkeys(pending)),'audio_certified':False}

def probe(path):
    r=subprocess.run(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=sample_rate,channels,codec_name,duration:format=duration','-of','json',str(path)],capture_output=True,text=True,check=True)
    info=json.loads(r.stdout); streams=info.get('streams',[])
    if not streams: raise ValueError('No audio stream')
    s=streams[0]
    f=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(path),'-map','0:a:0','-af','ebur128=peak=true+sample','-f','null','-'],capture_output=True,text=True,check=True)
    summary=f.stderr.rsplit('Summary:',1)[-1]
    def metric(pattern):
        m=re.search(pattern,summary,re.S)
        if not m or m.group(1) in ('-inf','inf'): return None
        return float(m.group(1))
    peak=metric(r'Sample peak:\s*Peak:\s*([-\d.inf]+)\s*dBFS'); true=metric(r'True peak:\s*Peak:\s*([-\d.inf]+)\s*dBFS')
    return {'duration_s':float(s.get('duration') or info['format']['duration']),'sample_rate_hz':int(s['sample_rate']),'channels':s['channels'],'codec':s['codec_name'],'integrated_lufs':metric(r'Integrated loudness:\s*I:\s*([-\d.inf]+)\s*LUFS'),'sample_peak_dbfs':peak,'true_peak_dbtp':true,'near_full_scale_candidate':None if peak is None else peak>=-0.1,'audio_certified':False,'note':'Technical measurements only; no word, voice, noise, mix or sync judgment.'}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('mode',choices=['audit','probe']);ap.add_argument('file');a=ap.parse_args()
    try: result=audit(json.loads(Path(a.file).read_text())) if a.mode=='audit' else probe(a.file)
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError) as e: print(json.dumps({'error':str(e)}));return 1
    print(json.dumps(result,ensure_ascii=False,indent=2));return int(result.get('contract')=='FAIL')
if __name__=='__main__': raise SystemExit(main())
