"""CPU technical check, sync conditioning only. Run from MMAudio with a video path."""
import sys,torch,numpy as np,soundfile as sf
from pathlib import Path
from mmaudio.eval_utils import generate,small_16k as m,FeaturesUtils,FlowMatching
from mmaudio.model.networks import get_my_mmaudio
from mmaudio.ext.synchformer import Synchformer
import subprocess
torch.set_num_threads(3)
@torch.inference_mode()
def main():
 cfg=m.seq_cfg;cfg.duration=2
 net=get_my_mmaudio('small_16k').eval()
 net.load_weights(torch.load(m.model_path,map_location='cpu',weights_only=True))
 net.update_seq_lengths(cfg.latent_seq_len,cfg.clip_seq_len,cfg.sync_seq_len)
 class Timing(FeaturesUtils):
  def encode_text(self,text):return net.get_empty_string_sequence(len(text))
 feat=Timing(tod_vae_ckpt=m.vae_path,enable_conditions=False,mode=m.mode,bigvgan_vocoder_ckpt=m.bigvgan_16k_path,need_vae_encoder=False)
 feat.synchformer=Synchformer()
 feat.synchformer.load_state_dict(torch.load(m.synchformer_ckpt,map_location='cpu',weights_only=True))
 feat.eval()
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss','1.5','-i',sys.argv[1],'-vf','fps=25,scale=-2:224:flags=bicubic,crop=224:224','-frames:v','50','-f','rawvideo','-pix_fmt','rgb24','-'])
 video=torch.from_numpy(np.frombuffer(raw,np.uint8).copy().reshape(1,50,224,224,3)).permute(0,1,4,2,3).float()/127.5-1.
 a=generate(None,video,[''],feature_utils=feat,net=net,fm=FlowMatching(min_sigma=0,inference_mode='euler',num_steps=8),rng=torch.Generator().manual_seed(24),cfg_strength=3.,sync_batch_size_multiplier=1)
 x=a.flatten().numpy()[:32000]
 print('samples, peak, rms',len(x),np.abs(x).max(),np.sqrt(np.mean(x**2)),flush=True)
 assert np.isfinite(x).all() and x.std()>1e-6
 sf.write('timing.wav',x,16000)
main()
