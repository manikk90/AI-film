"""Small regression for versioned mesh registry; no production data."""
import json, tempfile, unittest
from pathlib import Path
from build_v3 import build, ROOT
class TestV3(unittest.TestCase):
    def test_positive_and_negative(self):
        root=ROOT/'assets'; reg=root/'asset_registry_v3.json'; scene=root/'mesh_example_v3.json'
        with tempfile.TemporaryDirectory() as tmp:
            t=Path(tmp); build(reg,scene,t/'ok.html',t/'qc.json'); q=json.loads((t/'qc.json').read_text());self.assertEqual(len(q['registry']),4);self.assertEqual(q['gates']['character'],'pending visual approval')
            for field,value in [('asset_version','invalid'),('asset_id','missing')]:
                d=json.loads(scene.read_text());d['entities'][0][field]=value;(t/'bad.json').write_text(json.dumps(d))
                with self.assertRaises(ValueError):build(reg,t/'bad.json',t/'bad.html',t/'badqc.json')
            r=json.loads(reg.read_text());r['assets'][0]['sha256']='0'*64
            for a in r['assets']:a['path']=str(root/a['path'])
            (t/'badreg.json').write_text(json.dumps(r))
            with self.assertRaises(ValueError):build(t/'badreg.json',scene,t/'bad.html',t/'badqc.json')
if __name__=='__main__':unittest.main()
