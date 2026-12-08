"""Regression tests for the declared creative-plan gate; no visual quality inference."""
import copy
import json
import unittest
from pathlib import Path
from audit_creative import audit, digest

ROOT = Path(__file__).resolve().parents[1]


class CreativeAuditTests(unittest.TestCase):
    def setUp(self):
        self.scene = json.loads((ROOT / 'assets/creative_scene.example.json').read_text())
        self.plan = json.loads((ROOT / 'assets/creative-plan.example.json').read_text())

    def test_valid_declarations_do_not_certify_visual_quality(self):
        report = audit(self.scene, self.plan)
        self.assertEqual(report['plan_status'], 'pass')
        self.assertEqual(report['visual_acceptance'], 'not certified by this script')

    def test_missing_purpose(self):
        self.plan['shots'][0].pop('purpose')
        self.assertEqual(audit(self.scene, self.plan)['plan_status'], 'fail')

    def test_duplicate_shot(self):
        self.plan['shots'].append(copy.deepcopy(self.plan['shots'][0]))
        self.assertEqual(audit(self.scene, self.plan)['plan_status'], 'fail')

    def test_stale_scene(self):
        self.scene['lighting']['ambient'] += 0.01
        self.assertNotEqual(self.plan['scene_digest'], digest(self.scene))
        self.assertEqual(audit(self.scene, self.plan)['plan_status'], 'fail')

    def test_evidenceless_pass(self):
        self.plan['review']['lighting'] = {'status': 'pass'}
        self.assertEqual(audit(self.scene, self.plan)['plan_status'], 'fail')

    def test_no_alternatives(self):
        self.plan['alternatives'] = []
        self.assertEqual(audit(self.scene, self.plan)['plan_status'], 'fail')

    def test_stale_review(self):
        self.plan['review']['lighting'] = {'status':'pass','artifact':'frame.png','sample':'3s','observation':'declared test','reviewer':'self','scene_digest':'old'}
        self.assertEqual(audit(self.scene, self.plan)['plan_status'], 'fail')


if __name__ == '__main__':
    unittest.main(verbosity=2)
