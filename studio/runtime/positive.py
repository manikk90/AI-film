import mediapipe as m,supervision as sv,numpy as np
v=m.tasks.vision
with v.PoseLandmarker.create_from_options(v.PoseLandmarkerOptions(base_options=m.tasks.BaseOptions(model_asset_path='pose.task'))) as p:
 pic=m.Image.create_from_file('pose.jpg')
 res=p.detect(pic)
 print('poses',len(res.pose_landmarks),'landmarks',len(res.pose_landmarks[0]))
 points=np.array([(lm.x*pic.width,lm.y*pic.height) for lm in res.pose_landmarks[0]])
 box=sv.Detections(xyxy=np.array([[*points.min(0),*points.max(0)]]))
 print('box',box.xyxy,box.area)
