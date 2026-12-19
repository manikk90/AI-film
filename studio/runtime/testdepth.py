import sys
sys.path.extend(['Depth-Anything-V2','v/lib/python3.12/site-packages'])
import cv2,torch,numpy as np
from depth_anything_v2.dpt import DepthAnythingV2
torch.set_num_threads(3)
m=DepthAnythingV2(encoder='vits',features=64,out_channels=[48,96,192,384])
m.load_state_dict(torch.load('small.pth',map_location='cpu',weights_only=True))
d=m.eval().infer_image(cv2.imread('proof.png'),196)
assert np.isfinite(d).all() and np.ptp(d)>0
print(d.shape,d.min(),d.max())
cv2.imwrite('depth.png',cv2.normalize(d,None,0,255,cv2.NORM_MINMAX).astype('uint8'))
