"""Browser regression for the V3.1 fixture. Run separately from dependency-free tests."""
import base64,json,tempfile,unittest,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
from build_v3 import build,ROOT
class Browser(unittest.TestCase):
    def test_workspace(self):
        with tempfile.TemporaryDirectory() as tmp,sync_playwright() as p:
            tmp=Path(tmp);a=ROOT/'assets';html=tmp/'scene.html';build(a/'asset_registry_v3.json',a/'mesh_example_v3.json',html,tmp/'qc.json')
            b=p.chromium.launch(headless=True,args=['--no-sandbox'],**({'executable_path':shutil.which('chromium')} if shutil.which('chromium') else {}));page=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html.read_text());page.wait_for_function('window.bobReady===true');
            def val(js):return page.evaluate(js)
            def edit(id,v):page.locator('#'+id).fill(str(v));page.locator('#'+id).press('Tab')
            initial=val('bobScene.entities[0].position[0]');edit('px',-2.5);self.assertEqual(val('bobScene.entities[0].position[0]'),-2.5);page.locator('#undo').click();self.assertEqual(val('bobScene.entities[0].position[0]'),initial);page.locator('#redo').click();self.assertEqual(val('bobScene.entities[0].position[0]'),-2.5)
            page.locator('#scene-duration').evaluate('(e)=>e.closest("details").open=true');page.locator('#scene-duration').fill('10');page.locator('#retime').click();self.assertEqual(val('bobScene.duration'),10);self.assertEqual(val('bobScene.shots.map(s=>s.end)'),[3,6,10]);page.locator('#undo').click();self.assertEqual(val('bobScene.duration'),5)
            page.locator('#shot-end').fill('1.75');page.locator('#cut-edit').click();self.assertEqual(val('bobScene.shots[1].start'),1.75);page.locator('#undo').click()
            page.locator('#top-view').click();self.assertTrue(val('bobDebug.validCam(bobDebug.camera())'));page.locator('#save-camera').click();self.assertEqual(val('bobScene.shots[0].position[0]'),0);page.locator('#undo').click()
            page.locator('#fit').click();before=val('bobDebug.camera().position');edit('cx',6.5);page.locator('#save-end-camera').click();self.assertEqual(val('bobScene.shots[0].end_camera.position[0]'),6.5);val('bobSetFrame(18)');self.assertAlmostEqual(val('bobDebug.camera().position[0]'),(6.5+before[0])/2,places=6);page.locator('#clear-end-camera').click();val('bobSetFrame(0)')
            # camera equal to target is rejected; make Z/Y equal then X; previous X survives.
            edit('tx',6.2);edit('ty',3.5);edit('tz',7.8);self.assertTrue(val('bobDebug.validCam(bobDebug.camera())'));page.locator('#fit').click()
            page.locator('#ground-enable').uncheck();self.assertFalse(val('bobScene.world.enabled'));page.locator('#undo').click();self.assertTrue(val('bobScene.world.enabled'))
            page.locator('#unlock').check();edit('scale',3);page.locator('#handoff').click();self.assertIn('BLOCKED',page.locator('#qc').inner_text());page.locator('#restore').click();self.assertEqual(val('bobScene.entities[0].scale'),.85)
            # Direct rendered surface picking: choose a visible pixel belonging to second actor.
            point=val('(()=>{for(let y=0;y<450;y+=2)for(let x=0;x<800;x+=2)if(bobDebug.pickAt(x,y)==="fox_b")return [x,y];return null})()');self.assertIsNotNone(point);rect=page.locator('#c').bounding_box();page.mouse.click(rect['x']+point[0]*rect['width']/800,rect['y']+point[1]*rect['height']/450);self.assertEqual(page.locator('#selected').inner_text(),'Fox B')
            page.locator('#multi').click();self.assertEqual(page.locator('.board-tile').count(),4);page.locator('#review-close').click();
            with page.expect_download() as d:page.locator('#html').click()
            d.value.save_as(tmp/'saved.html');p2=b.new_page();p2.on('pageerror',lambda e:errors.append(str(e)));p2.set_content((tmp/'saved.html').read_text());p2.wait_for_function('window.bobReady===true');self.assertEqual(p2.evaluate('bobScene.entities[0].position[0]'),-2.5);self.assertEqual(errors,[]);b.close()
if __name__=='__main__':unittest.main(verbosity=2)
