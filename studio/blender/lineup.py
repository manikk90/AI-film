"""Character lineup render: N characters side by side (EEVEE, AgX, soft 3-point light, plain gradient background).

    blender -b -P studio/blender/lineup.py -- --out projects/<slug>/stills/lineup.png \
        [--cast cast.json|cast.py] [--faces projects/<slug>/assets/faces] [--width 1920] [--samples 24]

Cast file: JSON {"characters": [...]} or a .py that defines CAST = [...]; each entry:
  {"name": "Bean", "body_colour": "#4aa3ff", "skin_colour": "#ffd9b3", "face_set": "base",
   "extras": ["armbands", {"kind": "hair", "style": "spiky", "colour": "#222222"}], "scale": 1.0,
   "expr": "smile", "pose": "wave"}
`pose` is one of the quick poses below. With no cast, a built-in demo of 6 varied characters is drawn and the render
is labelled DEMO (synthetic characters, not any film's cast).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
import kit  # noqa: E402
import story  # noqa: E402

# quick poses: name -> kwargs for kit.pose (end=(x, z[, fwd]), bend=(x, z[, fwd]))
POSES = {
    "stand": {},
    "wave": {"aR": ((0.30, 0.50), (0.28, 0.05)), "aL": ((0.10, -0.55), (0.08, 0))},
    "cheer": {"aL": ((0.22, 0.55), (0.22, 0.0)), "aR": ((0.22, 0.55), (0.22, 0.0))},
    "point": {"aL": ((0.62, 0.05), (0.0, -0.08)), "aR": ((0.10, -0.55), (0.08, 0))},
    "hips": {"aL": ((0.20, -0.18), (0.30, 0.0)), "aR": ((0.20, -0.18), (0.30, 0.0))},
    "step": {"lL": ((0.05, -0.45, 0.28), (0.0, 0.08)), "lR": ((0.0, -0.40, -0.18), (0.0, 0.05)),
             "aL": ((0.12, -0.5, -0.2), (0.08, 0)), "aR": ((0.12, -0.5, 0.2), (0.08, 0))},
    "aim": {"aR": ((0.05, 0.05, 0.50), (0.0, 0.08, 0.1)), "aL": ((0.0, 0.05, 0.40), (0.0, 0.08, 0.1))},
}

DEMO = [
    {"name": "Spike", "body_colour": "#4aa3ff", "skin_colour": "#ffd9b3", "face_set": "base", "expr": "grin",
     "extras": [{"kind": "hair", "style": "spiky", "colour": "#2b1b12"}, "armbands"], "pose": "cheer"},
    {"name": "Royal", "body_colour": "#c0392b", "skin_colour": "#f3c9a0", "face_set": "base", "expr": "smirk",
     "extras": [{"kind": "crown"}, {"kind": "garland", "colour": "#ff9f1a"}], "pose": "hips"},
    {"name": "Sage", "body_colour": "#f2a93b", "skin_colour": "#e9b88c", "face_set": "tilak", "expr": "smile",
     "extras": [{"kind": "hair", "style": "jata_bun", "colour": "#3a2a1c"}, {"kind": "halo"}], "pose": "stand"},
    {"name": "Critter", "body_colour": "#8e5a2b", "skin_colour": "#b87a45", "face_set": "muzzle", "expr": "laugh",
     "extras": [{"kind": "ears", "style": "monkey"}, "tail"], "pose": "wave"},
    {"name": "Archer", "body_colour": "#2e8b57", "skin_colour": "#e0b08a", "face_set": "base", "expr": "neutral",
     "extras": [{"kind": "pagdi", "colour": "#e0a31a"}, "bow", "quiver"], "pose": "aim"},
    {"name": "Bun", "body_colour": "#a46bd6", "skin_colour": "#ffe0c2", "face_set": "base", "expr": "cheer",
     "extras": [{"kind": "hair", "style": "bun", "colour": "#201a2b"}], "pose": "step"},
]


def load_cast(path):
    p = Path(path)
    if p.suffix == ".json":
        data = json.loads(p.read_text(encoding="utf-8"))
        return data["characters"] if isinstance(data, dict) else data
    ns = {}
    exec(compile(p.read_text(encoding="utf-8"), str(p), "exec"), ns)
    if "CAST" not in ns:
        raise SystemExit(f"{p} must define CAST = [...]")
    return ns["CAST"]


def text_label(txt, loc, size, colour="#1a1a1a"):
    cu = bpy.data.curves.new("lbl", "FONT")
    cu.body = txt
    cu.size = size
    cu.align_x = "CENTER"
    o = bpy.data.objects.new("lbl", cu)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (math.pi / 2 - 0.0, 0, 0)
    cu.materials.append(kit.make_mat("lbl_m", colour, 1.0))
    return o


def build(cast, faces_root, demo, width=1920, samples=24):
    sc = bpy.context.scene
    n = len(cast)
    gap = 1.55
    height = int(width * 0.48)
    story.scene_setup(res=(width, height), fps=30, samples=samples, motion_blur=False)
    story.gradient_world("#bfe0f2", "#f7ecd9")
    # floor
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    floor = bpy.context.object
    floor.data.materials.append(kit.make_mat("floor", "#efe3cf", 0.95))
    handles = []
    span = gap * (n - 1)
    for i, spec in enumerate(cast):
        x = -span / 2 + i * gap
        c = kit.make_character(spec.get("name", f"c{i}"), spec.get("body_colour", "#4aa3ff"),
                               spec.get("skin_colour", "#ffd9b3"), spec.get("face_set", "base"),
                               spec.get("extras", []), spec.get("scale", 1.0), (x, 0, 0), faces_root=faces_root)
        kit.pose(c, 1, **POSES.get(spec.get("pose", "stand"), {}))
        kit.face_key(c, 1, spec.get("expr", "smile"))
        handles.append(c)
        text_label(spec.get("name", f"c{i}"), (x, -2.4, 0.06), 0.2)
    if demo:
        text_label("DEMO LINEUP - synthetic characters, not a film cast", (0, -0.9, 2.55), 0.15, "#7a1f1f")
    story.rig_lights(centre=(0, 0, 1.1), scale=1.0, key=1500, fill=900, rim=700)
    dist = (span + 2.4) / (2 * math.tan(math.radians(14)))
    cd = bpy.data.cameras.new("cam")
    cd.lens = 70
    cam = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(cam)
    cam.location = (0, -dist, 1.0)
    cam.rotation_euler = (math.radians(90) - math.atan2(0.0, dist), 0, 0)
    sc.camera = cam
    return handles


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--cast")
    ap.add_argument("--out", required=True)
    ap.add_argument("--faces")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--save-blend")
    a = ap.parse_args(argv)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cast = load_cast(a.cast) if a.cast else DEMO
    build(cast, a.faces, not a.cast, a.width, a.samples)
    sc = bpy.context.scene
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(out)
    if a.save_blend:
        bpy.ops.wm.save_as_mainfile(filepath=a.save_blend)
    import time
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"LINEUP {out} {time.time() - t:.1f}s")


if __name__ == "__main__":
    main()
