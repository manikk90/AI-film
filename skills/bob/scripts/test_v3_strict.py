import copy,json,unittest,tempfile
from pathlib import Path
from build_v3 import build,ROOT
from validate_v3 import validate
class Strict(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(); t=Path(cls.temp.name);a=ROOT/'assets'
        build(a/'asset_registry_v3.json',a/'mesh_example_v3.json',t/'scene.html',t/'qc.json')
        cls.payload=json.JSONDecoder().raw_decode((t/'scene.html').read_text().split('const DATA=/*BOB_V2*/',1)[1])[0]
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def check(self,s):return validate(s,self.payload['assets'],self.payload['scene']['asset_registry'])
    def test_valid(self):self.assertEqual(self.check(self.payload['scene'])['actor_count'],2)
    def test_mutations(self):
        changes=[('scale',lambda s:s['entities'][0].update(scale=3)),('reverse keys',lambda s:s['entities'][0]['motion'].reverse()),('duplicate shot',lambda s:s['shots'][1].update(id=s['shots'][0]['id'])),('missing lights',lambda s:s.pop('lighting')),('camera zero',lambda s:s['shots'][0].update(position=s['shots'][0]['target'][:])),('no actors',lambda s:s.update(entities=[e for e in s['entities'] if e['kind']!='actor'])),('invalid position',lambda s:s['entities'][0].update(position=[1,2])),('NaN',lambda s:s['entities'][0].update(yaw=float('nan'))),('out of bounds key',lambda s:s['entities'][0]['motion'][-1].update(time=10)),('off grid cut',lambda s:s['shots'][0].update(end=1.51)),('bad color',lambda s:s['entities'][0].update(color='broken')),('missing world',lambda s:s.pop('world')),('bad stop',lambda s:s['entities'][0].update(stop=100)),('duplicate entity',lambda s:s['entities'][1].update(id=s['entities'][0]['id'])),('bad asset version',lambda s:s['entities'][0].update(asset_version='unknown'))]
        for name,change in changes:
            with self.subTest(name=name):
                s=copy.deepcopy(self.payload['scene']);change(s)
                with self.assertRaises(ValueError):self.check(s)
    def test_top_and_empty_actor_scene(self):
        s=copy.deepcopy(self.payload['scene']);s['shots'][0].update(position=[0,10,0],target=[0,0,0]);self.check(s)
        s['scene_mode']='environment_only';s['entities']=[e for e in s['entities'] if e['kind']!='actor'];self.assertEqual(self.check(s)['actor_count'],0)
if __name__=='__main__':unittest.main(verbosity=2)
