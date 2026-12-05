"""SYNTHETIC demo scene for the stickman-kit pipeline (2 shots, 3 s, one cut). Not a film: two demo characters, a
stand-in cut at frame 46, synthetic words for the lip flap. Used to prove scene -> render -> compose -> mix end to end.

    blender -b -P studio/blender/demo_scene.py -- --project projects/<slug> [--samples 10] [--res 1080x1920]
Writes <project>/story.blend, cuts.json, overlays.json, sfx_events.json, landings.json.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
import kit  # noqa: E402
import story  # noqa: E402

FPS, TOTAL, CUT = 30, 90, 46
WORDS = [{"start": 1.6, "end": 1.95}, {"start": 2.0, "end": 2.3}, {"start": 2.4, "end": 2.9}]  # synthetic timings


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--res", default="1080x1920")
    a = ap.parse_args(argv)
    proj = Path(a.project)
    w, h = (int(v) for v in a.res.split("x"))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = story.scene_setup(res=(w, h), fps=FPS, samples=a.samples, motion_blur=False)
    sc.render.use_file_extension = True
    sc.frame_start, sc.frame_end = 1, TOTAL
    story.gradient_world("#bfe0f2", "#f7ecd9")
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    bpy.context.object.data.materials.append(kit.make_mat("floor", "#efe3cf", 0.95))
    faces = str(proj / "assets" / "faces")
    spike = kit.make_character("Spike", "#4aa3ff", "#ffd9b3", "base", [{"kind": "hair", "style": "spiky", "colour": "#2b1b12"}],
                               1.0, (0, 0, 0), faces_root=faces)
    crit = kit.make_character("Critter", "#8e5a2b", "#b87a45", "muzzle", [{"kind": "ears", "style": "monkey"}, "tail"],
                              1.0, (0, 0, 0), faces_root=faces)
    kit.pose(spike, 1)
    kit.face_key(spike, 1, "smile")
    kit.face_key(spike, 30, "grin")
    kit.bob(spike, 1, CUT - 1)
    story.drop_in(spike, 18, 2.5, splash=True)
    kit.pose(crit, CUT, aR=((0.30, 0.50), (0.28, 0.05)))
    kit.face_key(crit, CUT, "neutral")
    kit.bob(crit, CUT, TOTAL)
    kit.lipflap(crit, [{"start": CUT / FPS + w_["start"] - 1.5, "end": CUT / FPS + w_["end"] - 1.5} for w_ in WORDS], FPS)
    story.park(crit, 1, CUT)
    story.park(spike, CUT, TOTAL + 1)
    story.rig_lights(centre=(0, 0, 1.0), scale=1.0, key=1500, fill=900, rim=700)
    story.bind_shots([
        {"name": "wide", "start": 1, "cam": (0, -4.6, 1.15), "look": (0, 0, 0.95), "lens": 40},
        {"name": "close", "start": CUT, "cam": (0, -3.0, 1.3), "look": (0, 0, 1.2), "lens": 40},
    ])
    sc.render.filepath = str(proj / "frames" / "f_")
    bpy.ops.wm.save_as_mainfile(filepath=str(proj / "story.blend"))
    (proj / "cuts.json").write_text(json.dumps({"fps": FPS, "cuts": [CUT]}), encoding="utf-8")
    (proj / "overlays.json").write_text(json.dumps(
        [{"text": "SYNTHETIC DEMO", "start": 0.2, "end": 2.8, "y": 480, "size": 110,
          "progress": [{"label": "demo", "value": 0.5}]}]), encoding="utf-8")
    (proj / "landings.json").write_text(json.dumps([17 / FPS]), encoding="utf-8")
    print("DEMO_SCENE ok", proj / "story.blend")


if __name__ == "__main__":
    main()
