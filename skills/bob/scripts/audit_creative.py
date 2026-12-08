#!/usr/bin/env python3
"""Check declared creative plan coverage and version binding, not rendered quality."""
import argparse
import hashlib
import json
from pathlib import Path

DOMAINS = ('story_read', 'production_design', 'palette_materials', 'composition',
           'lighting', 'performance', 'editorial_continuity', 'reference_quality')
FIELDS = ('beat', 'purpose', 'first_read', 'layers', 'camera_intent', 'light_intent',
          'performance', 'cut_motivation')


def digest(scene):
    return hashlib.sha256(json.dumps(scene, sort_keys=True, separators=(',', ':'),
                                    ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def audit(scene, plan):
    errors = []
    if plan.get('schema') != 'bob.creative/1':
        errors.append('schema mismatch')
    if plan.get('scene_digest') != digest(scene):
        errors.append('stale or mismatched scene digest')
    for field in ('objective', 'audience_inference', 'emotional_transition', 'selected_direction',
                  'world_logic', 'palette', 'motivated_light', 'locks', 'sound_role'):
        if not filled(plan.get(field)):
            errors.append('missing ' + field)
    options = plan.get('alternatives', [])
    if not isinstance(options, list) or len(options) < 2 or not all(filled(x) for x in options) or len(set(options)) < 2:
        errors.append('compare two distinct declared directions')
    expected = {s['id'] for s in scene['shots']}
    items = plan.get('shots', [])
    if not isinstance(items, list) or any(not isinstance(s, dict) for s in items):
        items = []
        errors.append('invalid shot declarations')
    ids = [s.get('id') for s in items]
    if len(ids) != len(expected) or set(ids) != expected:
        errors.append('shot IDs must cover scene exactly once')
    for s in items:
        for field in FIELDS:
            if not filled(s.get(field)):
                errors.append(f"{s.get('id')}: missing {field}")
    # A review is a human/model observation, not a software inference. Never award visual pass here.
    review = plan.get('review', {})
    reported = {}
    for domain in DOMAINS:
        entry = review.get(domain, {}) if isinstance(review, dict) else {}
        status = entry.get('status', 'pending') if isinstance(entry, dict) else 'pending'
        if status not in ('pending', 'fail', 'pass'):
            errors.append('invalid review status: ' + domain)
            status = 'pending'
        if status != 'pending' and not all(filled(entry.get(k)) for k in ('artifact', 'sample', 'observation', 'reviewer')):
            errors.append('missing review evidence: ' + domain)
            status = 'pending'
        if status != 'pending' and entry.get('scene_digest') != digest(scene):
            errors.append('stale review: ' + domain)
            status = 'pending'
        reported[domain] = status
    return {'plan_status': 'fail' if errors else 'pass', 'errors': errors,
            'reported_visual_observations': reported,
            'visual_acceptance': 'not certified by this script',
            'owner_approval': 'not certified by this script'}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene'); p.add_argument('plan'); p.add_argument('--out')
    a = p.parse_args()
    result = audit(json.loads(Path(a.scene).read_text()), json.loads(Path(a.plan).read_text()))
    text = json.dumps(result, indent=2)
    if a.out:
        Path(a.out).write_text(text + '\n')
    print(text)
    raise SystemExit(int(result['plan_status'] != 'pass'))
