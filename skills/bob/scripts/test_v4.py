"""V4 cross-runtime rig and attachment regression. Synthetic fixtures only."""
import json,unittest,copy,tempfile,shutil
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
from build_v3 import build,ROOT
from rig_runtime import state,position,transform,motion_position
from validate_v3 import validate

class V4(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();p=Path(cls.tmp.name);a=ROOT/'assets';cls.html=p/'scene.html';build(a/'asset_registry_v4.json',a/'mesh_example_v4.json',cls.html,p/'qc.json');cls.payload=json.JSONDecoder().raw_decode(cls.html.read_text().split('const DATA=/*BOB_V2*/',1)[1])[0]
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def test_rig_math(self):
        s=self.payload['scene'];m=self.payload['assets']['courier'];e=copy.deepcopy(s['entities'][0]);t=3.25;v,j=state(m,e,t);e['pose']={'R_elbow':[0,0,0]};v2,j2=state(m,e,t);np.testing.assert_allclose(v,v2,atol=3e-7);np.testing.assert_allclose(j,j2,atol=3e-7)
        e['pose']['R_elbow']=[35,0,0];v2,j2=state(m,e,t);self.assertGreater(np.max(abs(v-v2)),.03);idx=m['joint_names'].index('R_elbow');w=m['joint_names'].index('R_wrist');np.testing.assert_allclose(j[idx],j2[idx],atol=1e-7);self.assertAlmostEqual(np.linalg.norm(j[idx]-j[w]),np.linalg.norm(j2[idx]-j2[w]),places=6)
        # Authored clip ends without looping to start.
        _,end=state(m,s['entities'][0],6,False);_,last=state(m,s['entities'][0],5.999,False);np.testing.assert_allclose(end,last,atol=.001)
    def test_invalid_pose_attachment(self):
        p=self.payload;a=p['assets'];m=p['scene']['asset_registry'];s=copy.deepcopy(p['scene']);s['entities'][0]['pose']={'wrong':[0,0,0]};self.assertRaises(ValueError,validate,s,a,m);s=copy.deepcopy(p['scene']);s['entities'][-1]['attachment']={'actor_id':'missing','joint':'R_wrist','offset_m':[0,0,0]};self.assertRaises(ValueError,validate,s,a,m)
    def test_browser(self):
        p=self.payload;s=p['scene'];a=p['assets'];e=s['entities'][0];t=3.25;errors=[]
        with sync_playwright() as pw:
            exe=shutil.which('chromium');b=pw.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':exe} if exe else {}));page=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True);page.on('pageerror',lambda x:errors.append(str(x)));page.set_content(self.html.read_text(),timeout=60000);page.wait_for_function('window.bobReady===true',timeout=60000);page.evaluate('bobSetFrame(78)');before=page.evaluate("document.getElementById('c').toDataURL()");
            # Actual browser editing and render, then numerical cross-runtime match.
            page.locator('#rig-joint').select_option('R_elbow');page.locator('#rig-x').fill('35');page.locator('#rig-x').press('Tab');self.assertNotEqual(before,page.evaluate("document.getElementById('c').toDataURL()"));actual=page.evaluate("bobRig.state('courier',3.25)");ed=copy.deepcopy(e);ed['pose']={'R_elbow':[35,0,0]};v,j=state(a['courier'],ed,t);np.testing.assert_allclose(np.array(actual['vertices']).reshape(-1,3),v,atol=3e-6);np.testing.assert_allclose(np.array(actual['joints']).reshape(-1,3),j,atol=3e-6)
            # Attach using visible UI; verify live follow and preserve the relative offset.
            page.locator('#objects button').filter(has_text='Parcel on bench').click();page.locator('#attach-actor').select_option('courier');page.locator('#attach-joint').select_option('R_wrist');page.locator('#attach').click();d=page.evaluate('bobScene.entities.find(e=>e.id==="parcel").attachment');self.assertEqual(d['joint'],'R_wrist');q=page.evaluate("[bobRig.position('parcel',3.25),bobRig.position('parcel',4.25),bobRig.jointWorld('courier','R_wrist',3.25),bobRig.jointWorld('courier','R_wrist',4.25)]");np.testing.assert_allclose(np.array(q[0])-q[2],np.array(q[1])-q[3],atol=1e-6);self.assertTrue(page.locator('#px').is_disabled());page.locator('#objects button').filter(has_text='Courier').click()
            page.evaluate('bobSetFrame(84)');page.screenshot(path=str(Path(self.tmp.name)/'interface.png'));page.locator('#multi').click();self.assertEqual(page.locator('.board-tile').count(),4);page.locator('#review-close').click()
            with page.expect_download(timeout=60000) as d:page.locator('#html').click()
            out=Path(self.tmp.name)/'saved.html';d.value.save_as(out);p2=b.new_page();p2.set_content(out.read_text(),timeout=60000);p2.wait_for_function('window.bobReady===true');self.assertEqual(p2.evaluate('bobScene.entities.length'),len(s['entities']));self.assertEqual(p2.evaluate("bobScene.entities[0].pose.R_elbow"),[35,0,0]);self.assertEqual(p2.evaluate("bobScene.entities.find(e=>e.id==='parcel').attachment.joint"),'R_wrist');page.locator('#objects button').filter(has_text='Parcel on bench').click();page.locator('#detach').click();self.assertTrue(page.locator('#px').is_enabled());page.locator('#objects button').filter(has_text='Courier').click();page.locator('#rig-reset').click();self.assertEqual(page.evaluate("bobScene.entities[0].pose??null"),None);self.assertEqual(errors,[]);b.close()
if __name__=='__main__':unittest.main(verbosity=2)
