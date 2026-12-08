#!/usr/bin/env python3
"""Native VTK preview of V3 compiled scene. Not Blender, not pixel-identical to browser."""
import argparse, base64, json, math, tempfile
from pathlib import Path
import numpy as np
import vtk
from render_native import position, poly_actor, rgb

def render(html,out,t,width=960,height=540):
    text=Path(html).read_text(); payload=json.JSONDecoder().raw_decode(text.split('const DATA=/*BOB_V2*/',1)[1])[0]; s=payload['scene']; assets=payload['assets']; r=vtk.vtkRenderer(); r.SetBackground(*[v/255 for v in s['lighting']['sky_bottom']]);r.SetBackground2(*[v/255 for v in s['lighting']['sky_top']]);r.GradientBackgroundOn();r.AutomaticLightCreationOff();w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetSize(width,height);w.SetMultiSamples(4);w.AddRenderer(r)
    def mat(a,c):a.GetProperty().SetColor(*c);a.GetProperty().SetAmbient(s['lighting']['ambient']);a.GetProperty().SetDiffuse(.8);a.GetProperty().SetSpecular(.04);r.AddActor(a);return a
    world_spec=s['world']; extent=world_spec['extent']; half=world_spec['path_width']/2
    def strip(z0,z1,color):
        if z1<=z0:return
        pts=[[-extent,-.025,z0],[extent,-.025,z0],[extent,-.025,z1],[-extent,-.025,z1]]
        mat(poly_actor(np.asarray(pts),[0,2,1,0,3,2]),rgb(color))
    if world_spec['enabled']:
        strip(-extent,-half,world_spec['ground_color']);strip(-half,half,world_spec['path_color']);strip(half,extent,world_spec['ground_color'])
    with tempfile.TemporaryDirectory() as tmp:
        textures={}; readers=[]
        for id,m in assets.items():
            if m['kind']!='skinned':continue
            path=Path(tmp)/(id+'.png');path.write_bytes(base64.b64decode(m['texture'].split(',',1)[1]));reader=vtk.vtkPNGReader();reader.SetFileName(str(path));reader.Update();readers.append(reader);tex=vtk.vtkTexture();tex.SetInputConnection(reader.GetOutputPort());tex.InterpolateOn();textures[id]=tex
        for e in s['entities']:
            m=assets[e['asset_id']];p=position(e,t);k=e['scale'];ang=math.radians(e['yaw']);rot=np.array([[math.cos(ang),0,math.sin(ang)],[0,1,0],[-math.sin(ang),0,math.cos(ang)]])
            def world(v):return np.asarray(v).reshape(-1,3)*k@rot.T+p
            if m['kind']=='static':
                for part in m['parts']:mat(poly_actor(world(part['vertices']),part['indices']),tuple(a*b for a,b in zip(rgb(part['color']),rgb(e['color']))))
            else:
                stop=e.get('stop',1e9);name='Survey' if t>=stop and 'Survey' in m['clips'] else e['clip'];tt=t-stop if t>=stop else t;c=m['clips'][name];f=tt%c['duration']/c['duration']*(c['count']-1);a=int(f);b=min(a+1,c['count']-1);v=np.frombuffer(base64.b64decode(c['frames']),dtype='<f4').reshape(c['count'],-1,3);uv=np.array(m['uv']).reshape(-1,2);uv[:,1]=1-uv[:,1];obj=poly_actor(world(v[a]*(1-f+a)+v[b]*(f-a)),m['indices'],uv);obj.SetTexture(textures[e['asset_id']]);mat(obj,rgb(e['color']))
        for loc,intensity,color in [(np.array(s['lighting']['direction'])*20,s['lighting']['intensity']*1.6,(1,.91,.78)),([4,8,-6],.35,(.77,.87,1))]:
            light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*loc);light.SetFocalPoint(0,0,0);light.SetColor(*color);light.SetIntensity(intensity);light.SetPositional(False);r.AddLight(light)
        sh=next((v for v in s['shots'] if v['start']<=t<v['end']),s['shots'][-1]);
        if 'end_camera' in sh:
            k=max(0,min(1,(t-sh['start'])/(sh['end']-sh['start'])));sh={**sh,**{a:(np.array(sh[a])*(1-k)+np.array(sh['end_camera'][a])*k).tolist() for a in ('position','target')},'lens':sh['lens']*(1-k)+sh['end_camera']['lens']*k}
        camera=r.GetActiveCamera();camera.SetPosition(*sh['position']);camera.SetFocalPoint(*sh['target']);direction=np.array(sh['target'])-np.array(sh['position']);direction=direction/np.linalg.norm(direction);camera.SetViewUp(*( (0,0,1) if abs(direction[1])>.999 else (0,1,0)));camera.SetUseHorizontalViewAngle(True);camera.SetViewAngle(math.degrees(2*math.atan(36/(2*sh['lens']))));r.ResetCameraClippingRange();r.UseShadowsOn();w.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(w);cap.ReadFrontBufferOff();cap.Update();writer=vtk.vtkPNGWriter();writer.SetFileName(str(out));writer.SetInputConnection(cap.GetOutputPort());writer.Write();print('Native',w.GetClassName(),out);w.Finalize()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('html');p.add_argument('out');p.add_argument('--time',type=float,default=2.5);p.add_argument('--width',type=int,default=960);p.add_argument('--height',type=int,default=540);a=p.parse_args();render(a.html,a.out,a.time,a.width,a.height)
