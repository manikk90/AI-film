#!/usr/bin/env python3
"""Native VTK/EGL proof renderer for bob.meshscene/2, independent of browser.
Requires vtk + numpy. This is not Blender. Native export is a sampled PNG.
"""
import argparse,base64,json,math,tempfile
from pathlib import Path
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk

def load_mesh(path):
    m=json.loads(Path(path).read_text());m['frames']={k:np.frombuffer(base64.b64decode(v['frames']),dtype='<f4').reshape(v['count'],-1,3) for k,v in m['clips'].items()};return m

def position(e,t):
    if not e.get('motion'):return np.array(e['position'],float)
    ks=e['motion'];return np.array([np.interp(t,[k['time'] for k in ks],[k['position'][j] for k in ks]) for j in range(3)])

def sample(m,e,t):
    stop=e.get('stop',1e9);name='Survey' if t>=stop else e['clip'];t=t-stop if t>=stop else t;c=m['clips'][name];f=t%c['duration']/c['duration']*(c['count']-1);a=int(f);b=min(a+1,c['count']-1);v=(m['frames'][name][a]*(1-(f-a))+m['frames'][name][b]*(f-a))*e['scale'];ang=math.radians(e['yaw']);rot=np.array([[math.cos(ang),0,math.sin(ang)],[0,1,0],[-math.sin(ang),0,math.cos(ang)]]);return v@rot.T+position(e,t)

def poly_actor(points,indices,uv=None,smooth=False):
    pts=vtk.vtkPoints();pts.SetData(numpy_to_vtk(np.asarray(points,np.float32),deep=True));polys=vtk.vtkCellArray()
    for a,b,c in np.array(indices).reshape(-1,3):polys.InsertNextCell(3);polys.InsertCellPoint(int(a));polys.InsertCellPoint(int(b));polys.InsertCellPoint(int(c))
    pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetPolys(polys)
    if uv is not None:arr=numpy_to_vtk(np.asarray(uv,np.float32),deep=True);arr.SetName('TCoords');pd.GetPointData().SetTCoords(arr)
    normals=vtk.vtkPolyDataNormals();normals.SetInputData(pd);normals.ComputeCellNormalsOn();normals.SetComputePointNormals(bool(smooth));normals.SetSplitting(not smooth);normals.ConsistencyOn();normals.Update();mapper=vtk.vtkPolyDataMapper();mapper.SetInputConnection(normals.GetOutputPort());actor=vtk.vtkActor();actor.SetMapper(mapper);
    if smooth:actor.GetProperty().SetInterpolationToPhong()
    return actor

def rgb(v):return tuple(int(v[i:i+2],16)/255 for i in (1,3,5))

def render(scene,mesh,out,t):
    s=json.loads(Path(scene).read_text());m=load_mesh(mesh);r=vtk.vtkRenderer();r.SetBackground(.57,.68,.69);r.SetBackground2(.84,.87,.82);r.GradientBackgroundOn();r.AutomaticLightCreationOff();w=vtk.vtkRenderWindow();w.SetOffScreenRendering(1);w.SetSize(960,540);w.SetMultiSamples(4);w.AddRenderer(r)
    def mat(a,color):a.GetProperty().SetColor(*color);a.GetProperty().SetAmbient(.48);a.GetProperty().SetDiffuse(.8);a.GetProperty().SetSpecular(.06);r.AddActor(a);return a
    def box(p,sz,color):src=vtk.vtkCubeSource();src.SetCenter(*p);src.SetXLength(sz[0]);src.SetYLength(sz[1]);src.SetZLength(sz[2]);mapr=vtk.vtkPolyDataMapper();mapr.SetInputConnection(src.GetOutputPort());a=vtk.vtkActor();a.SetMapper(mapr);return mat(a,color)
    def cone(p,rad,h,color,n=11):src=vtk.vtkConeSource();src.SetCenter(p[0],p[1]+h/2,p[2]);src.SetDirection(0,1,0);src.SetHeight(h);src.SetRadius(rad);src.SetResolution(n);mapr=vtk.vtkPolyDataMapper();mapr.SetInputConnection(src.GetOutputPort());a=vtk.vtkActor();a.SetMapper(mapr);return mat(a,color)
    box([0,-.13,0],[44,.2,44],(.29,.40,.28));box([0,-.02,0],[44,.035,3.1],(.56,.44,.28));
    with tempfile.TemporaryDirectory() as tmp:
        texpath=Path(tmp)/'texture.png';texpath.write_bytes(base64.b64decode(m['texture'].split(',',1)[1]));reader=vtk.vtkPNGReader();reader.SetFileName(str(texpath));reader.Update();tex=vtk.vtkTexture();tex.SetInputConnection(reader.GetOutputPort());tex.InterpolateOn();uv=np.array(m['uv']).reshape(-1,2);uv[:,1]=1-uv[:,1]
        for e in s['entities']:
            p=position(e,t);k=e['scale'];c=rgb(e['color']);
            if e['kind']=='actor':a=poly_actor(sample(m,e,t),m['indices'],uv);a.SetTexture(tex);mat(a,c)
            elif e['kind']=='tree':
                cone(p,.15*k,3.7*k,(.30,.20,.12),9)
                for j in range(4):cone(p+[0,(.8+j*.68)*k,0],(1.1-j*.17)*k,1.65*k,tuple(min(1,v+j*.035) for v in c))
            else:
                points=np.array([[-.65,0,-.48],[.62,0,-.4],[.55,0,.5],[-.6,0,.43],[-.37,.56,-.2],[.25,.68,-.22],[.35,.48,.27],[-.29,.48,.32]])*k+p
                a=poly_actor(points,[0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7,4,5,6,4,6,7]);mat(a,c)
        for loc,intensity,color in [([1,14,6],1.0,(1,.91,.78)),([4,8,-6],.55,(.77,.87,1))]:
            light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*loc);light.SetFocalPoint(0,0,0);light.SetColor(*color);light.SetIntensity(intensity);light.SetPositional(False);r.AddLight(light)
        sh=next((v for v in s['shots'] if v['start']<=t<v['end']),s['shots'][-1]);camera=r.GetActiveCamera();camera.SetPosition(*sh['position']);camera.SetFocalPoint(*sh['target']);camera.SetViewUp(0,1,0);camera.SetUseHorizontalViewAngle(True);camera.SetViewAngle(math.degrees(2*math.atan(36/(2*sh['lens']))));r.ResetCameraClippingRange();r.UseShadowsOn();w.Render();cap=vtk.vtkWindowToImageFilter();cap.SetInput(w);cap.ReadFrontBufferOff();cap.Update();writer=vtk.vtkPNGWriter();writer.SetFileName(str(out));writer.SetInputConnection(cap.GetOutputPort());writer.Write();print('Native',w.GetClassName(),out);w.Finalize()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('scene');p.add_argument('mesh');p.add_argument('out');p.add_argument('--time',type=float,default=2.25);a=p.parse_args();render(a.scene,a.mesh,a.out,a.time)
