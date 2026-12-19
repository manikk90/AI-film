import unittest,copy,tempfile,subprocess
from pathlib import Path
from sound_qc import audit,probe
class TestSound(unittest.TestCase):
    def setUp(self):
        self.p={'model':'eleven_v4','duration_s':10,'voices':{'A':{'voice_id':'example-only'}},'locked_lines':[{'id':'1','speaker':'A','text':'रुको!'}],'lines':[{'id':'1','speaker':'A','text':'रुको!','start_s':2,'end_s':4,'tags':['shouts']}]}
    def fail(self): self.assertEqual(audit(self.p)['contract'],'FAIL')
    def test_valid_pending(self): self.assertEqual(audit(self.p)['contract'],'PASS_TEXT_ONLY');self.assertFalse(audit(self.p)['audio_certified']);self.assertTrue(audit(self.p)['pending'])
    def test_words(self): self.p['lines'][0]['text']='चलो';self.fail()
    def test_speaker(self): self.p['lines'][0]['speaker']='B';self.fail()
    def test_time(self): self.p['lines'][0]['end_s']=11;self.fail()
    def test_visual(self): self.p['lines'][0]['tags']=['running'];self.fail()
    def test_ssml(self): self.p['lines'][0]['ssml_break_s']=1;self.fail()
    def test_model_tags(self): self.p['model']='eleven_multilingual_v2';self.fail()
    def test_consent(self): self.p['voices']['A']['cloned']=True;self.fail()
    def test_sung_exact(self): self.p['lines'][0].update(mode='sung',exact_melody=True);self.fail()
    def test_sing_candidate(self): self.p['lines'][0].update(mode='melodic_speech',tags=['singing']);self.assertEqual(audit(self.p)['contract'],'PASS_TEXT_ONLY')
    def test_approval_evidence(self): self.p['lines'][0]['review']='PASS';self.fail()
    def test_overlap(self):
        x=copy.deepcopy(self.p['lines'][0]);x['id']='2';self.p['lines'].append(x);self.p['locked_lines'].append({k:x[k] for k in ('id','speaker','text')});self.fail()
    def test_probe_synthetic(self):
        with tempfile.TemporaryDirectory() as tmp:
            f=Path(tmp)/'tone.wav';subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','sine=frequency=440:sample_rate=48000:duration=2','-y',str(f)],check=True)
            r=probe(f);self.assertAlmostEqual(r['duration_s'],2,places=3);self.assertEqual(r['sample_rate_hz'],48000);self.assertEqual(r['channels'],1);self.assertIsNotNone(r['true_peak_dbtp']);self.assertIsNotNone(r['integrated_lufs']);self.assertFalse(r['audio_certified'])
if __name__=='__main__': unittest.main()
