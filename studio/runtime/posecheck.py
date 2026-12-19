import mediapipe as m,supervision as sv,numpy as np
print(m.__version__,sv.__version__,sv.Detections(xyxy=np.array([[0,0,2,3]])).area,flush=True)
v=m.tasks.vision
with v.PoseLandmarker.create_from_options(v.PoseLandmarkerOptions(base_options=m.tasks.BaseOptions(model_asset_path='pose.task'))) as p:
 print('pose detections',len(p.detect(m.Image.create_from_file('proof.png')).pose_landmarks))
