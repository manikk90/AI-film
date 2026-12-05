"""Story-scene helpers for any Blender story film (bpy). General: no film-specific sets or cast in here.

    import story
    story.scene_setup(res=(1080, 1920), fps=30)
    cams = story.bind_shots([{"name": "s1", "start": 1, "cam": (0, -9, 1.6), "look": (0, 0, 1.4), "lens": 40}])
    cuts = story.cut_frames_from_words("words_final.json", ["pehle", "phir"], fps=30)
    story.park(char_root, 31, 90)          # hide between its shots
    story.drop_in(block, 120, 3.0)         # drop a block with ease-in + splash
    story.test_stills(per_shot=3, scale=0.4)   # contact sheet for the Gate 3 look

cut_frames_from_words and normalise_word are pure Python (importable without bpy).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = None


class StoryError(ValueError):
    pass


# ----------------------------------------------------------------------------- pure
def normalise_word(w):
    return re.sub(r"[^\wऀ-ॿ]+", "", str(w), flags=re.UNICODE).lower()


def _words_of(words_json):
    if isinstance(words_json, (str, Path)):
        with open(words_json, encoding="utf-8") as f:
            words_json = json.load(f)
    words = words_json.get("words") if isinstance(words_json, dict) else words_json
    if not isinstance(words, list) or not words:
        raise StoryError("words json has no 'words' list")
    for w in words:
        if "start" not in w or "text" not in w:
            raise StoryError("each word needs 'text' and 'start'")
    return words


def cut_frames_from_words(words_json, cue_words, fps=30, lead=0):
    """Frame number of each cut = start of the cue word, in order (a repeated word is found after the previous cue).
    cue_words: list of words, or (word, occurrence_from_1) pairs counted from the start of the track.
    lead: frames to cut early (e.g. 2). Raises StoryError listing any cue word that is not found."""
    words = _words_of(words_json)
    norm = [normalise_word(w["text"]) for w in words]
    frames, pos, missing = [], 0, []
    for cue in cue_words:
        occ = None
        if isinstance(cue, (tuple, list)):
            cue, occ = cue
        c = normalise_word(cue)
        hit = None
        if occ:
            seen = 0
            for i, n in enumerate(norm):
                if n == c:
                    seen += 1
                    if seen == occ:
                        hit = i
                        break
        else:
            for i in range(pos, len(norm)):
                if norm[i] == c:
                    hit = i
                    break
        if hit is None:
            missing.append(str(cue))
            continue
        pos = hit + 1
        frames.append(max(int(round(float(words[hit]["start"]) * fps)) - lead, 0))
    if missing:
        raise StoryError("cue words not found in the word timing: " + ", ".join(missing))
    return frames


# ----------------------------------------------------------------------------- scene
def _need():
    if bpy is None:
        raise RuntimeError("story.py needs Blender's python (bpy)")


def scene_setup(engine="BLENDER_EEVEE_NEXT", res=(1080, 1920), fps=30, view="AgX", motion_blur=True, samples=24,
                scene=None):
    """Render settings: EEVEE (software GL works, just slow), AgX, 1080x1920 at 30 fps, light motion blur."""
    _need()
    sc = scene or bpy.context.scene
    sc.render.engine = engine
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.view_settings.view_transform = view
    try:
        sc.view_settings.look = "None"
    except TypeError:
        pass
    try:
        sc.eevee.taa_render_samples = samples
    except AttributeError:
        pass
    for attr, val in (("use_motion_blur", motion_blur), ("motion_blur_shutter", 0.4)):
        try:
            setattr(sc.render, attr, val)
        except AttributeError:
            try:
                setattr(sc.eevee, attr, val)
            except AttributeError:
                pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    return sc


def gradient_world(top="#cfe3f5", bottom="#f4e7d3", scene=None):
    """Plain vertical gradient background (camera-space), which also lights the scene softly."""
    _need()
    sc = scene or bpy.context.scene
    w = bpy.data.worlds.new("AIFilm_World")
    w.use_nodes = True
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    import kit
    ramp.color_ramp.elements[0].color = kit.hex_rgba(bottom)
    ramp.color_ramp.elements[1].color = kit.hex_rgba(top)
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w
    return w


def rig_lights(centre=(0, 0, 1.2), scale=1.0, key=900.0, fill=350.0, rim=500.0):
    """Soft 3-point rig from area lights (key front-left-high, fill front-right, rim behind). Dark faces? raise fill."""
    _need()
    out = []
    for name, loc, energy, size in (("Key", (-4, -6, 6), key, 5.0), ("Fill", (5, -6, 2.5), fill, 6.0), ("Rim", (0, 6, 5), rim, 4.0)):
        ld = bpy.data.lights.new(name, "AREA")
        ld.energy = energy * scale * scale
        ld.size = size
        o = bpy.data.objects.new(name, ld)
        bpy.context.scene.collection.objects.link(o)
        o.location = (centre[0] + loc[0] * scale, centre[1] + loc[1] * scale, centre[2] + loc[2] * scale)
        d = Vector(centre) - o.location
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        out.append(o)
    return out


def bind_shots(shots, scene=None):
    """One camera per shot + a timeline marker bound to it, so the render cuts at each marker.
    shots: [{'name','start': frame, 'cam': (x,y,z), 'look': (x,y,z), 'lens': 40}]. Returns the camera objects."""
    _need()
    sc = scene or bpy.context.scene
    cams = []
    for s in shots:
        for k in ("name", "start", "cam", "look"):
            if k not in s:
                raise StoryError(f"shot is missing {k!r}: {s}")
        cd = bpy.data.cameras.new("cam_" + s["name"])
        cd.lens = s.get("lens", 40)
        o = bpy.data.objects.new("cam_" + s["name"], cd)
        sc.collection.objects.link(o)
        o.location = s["cam"]
        o.rotation_euler = (Vector(s["look"]) - Vector(s["cam"])).to_track_quat("-Z", "Y").to_euler()
        m = sc.timeline_markers.new(s["name"], frame=int(s["start"]))
        m.camera = o
        cams.append(o)
    if cams:
        sc.camera = cams[0]
    return cams


def park(obj, frame_hide, frame_show, park_z=-20.0):
    """Hide a character between its shots by moving it under the set (delta_location z, so walk keys on the
    location are untouched). A hold key sits on the frame before each move; all CONSTANT."""
    _need()
    o = obj["root"] if isinstance(obj, dict) else obj
    o.delta_location = (o.delta_location.x, o.delta_location.y, 0.0)
    for f, z in ((max(frame_hide - 1, 0), 0.0), (frame_hide, park_z), (max(frame_show - 1, 0), park_z), (frame_show, 0.0)):
        o.delta_location.z = z
        o.keyframe_insert("delta_location", index=2, frame=f)
    for fc in _fcs(o):
        if "delta_location" in fc.data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def _fcs(idb):
    import kit
    return kit._fcurves(idb)


def drop_in(obj, frame, height, splash=True, fall=9, splash_colour="#7fd3ff"):
    """Drop an object from `height` above its resting z, landing at `frame` with ease-in (it accelerates).
    Before the drop it is hidden from the render. splash: particle burst at the landing frame."""
    _need()
    o = obj["root"] if isinstance(obj, dict) else obj
    z0 = o.location.z
    f0 = frame - fall
    o.location.z = z0 + height
    o.keyframe_insert("location", index=2, frame=f0)
    o.location.z = z0
    o.keyframe_insert("location", index=2, frame=frame)
    for fc in _fcs(o):
        if fc.data_path == "location" and fc.array_index == 2:
            fc.keyframe_points[0].interpolation = "QUAD"
            fc.keyframe_points[0].easing = "EASE_IN"
    for f, hid in ((max(f0 - 1, 0), True), (f0, False)):
        o.hide_render = hid
        o.keyframe_insert("hide_render", frame=f)
        o.hide_viewport = hid
        o.keyframe_insert("hide_viewport", frame=f)
    for fc in _fcs(o):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    ps_obj = None
    if splash:
        ps_obj = _splash(o.location.copy(), frame, splash_colour)
    return ps_obj


def _splash(loc, frame, colour):
    em = bpy.data.objects.new("splash_emitter", bpy.data.meshes.new("splash_emitter"))
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.4)
    bm.to_mesh(em.data)
    bm.free()
    em.location = (loc.x, loc.y, loc.z)
    bpy.context.scene.collection.objects.link(em)
    em.show_instancer_for_render = False
    drop = bpy.data.objects.new("splash_drop", None)
    import kit
    bm2 = kit._uv_bm()
    bmesh.ops.create_uvsphere(bm2, u_segments=12, v_segments=8, radius=0.06, calc_uvs=True)
    me = bpy.data.meshes.new("splash_drop")
    bm2.to_mesh(me)
    bm2.free()
    drop = bpy.data.objects.new("splash_drop", me)
    me.materials.append(kit.make_mat("splash", colour, 0.2, emission=colour))
    bpy.context.scene.collection.objects.link(drop)
    drop.hide_render = True
    drop.location = (0, 0, -50)
    ps = em.modifiers.new("Splash", "PARTICLE_SYSTEM")
    st = ps.particle_system.settings
    st.count = 48
    st.frame_start = frame
    st.frame_end = frame + 1
    st.lifetime = 24
    st.emit_from = "FACE"
    st.normal_factor = 2.2
    st.render_type = "OBJECT"
    st.instance_object = drop
    st.particle_size = 1.0
    st.size_random = 0.6
    st.use_rotations = False
    try:
        st.effector_weights.gravity = 1.0
    except AttributeError:
        pass
    em.hide_render = False
    em.show_instancer_for_render = False
    return em


def _shot_ranges(sc):
    ms = sorted(sc.timeline_markers, key=lambda m: m.frame)
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].frame - 1 if i + 1 < len(ms) else sc.frame_end
        out.append((m.name, m.frame, max(end, m.frame)))
    if not out:
        out = [("all", sc.frame_start, sc.frame_end)]
    return out


def test_stills(per_shot=3, scale=0.4, out_dir=None, scene=None, name="stills"):
    """Render `per_shot` stills inside every shot (at 15/50/85 % for 3) at `scale` of full size, and a contact sheet.
    Returns {'frames': [...], 'files': [...], 'sheet': path}."""
    _need()
    import numpy as np
    sc = scene or bpy.context.scene
    out = Path(out_dir or Path(bpy.data.filepath).parent / "stills")
    out.mkdir(parents=True, exist_ok=True)
    old_pct, old_frame, old_path = sc.render.resolution_percentage, sc.frame_current, sc.render.filepath
    sc.render.resolution_percentage = int(round(scale * 100))
    files, frames = [], []
    fr = [0.15, 0.5, 0.85] if per_shot == 3 else [(i + 0.5) / per_shot for i in range(per_shot)]
    for sname, a, b in _shot_ranges(sc):
        for k, t in enumerate(fr):
            f = int(round(a + (b - a) * t))
            sc.frame_set(f)
            p = out / f"{name}_{sname}_{k + 1}_f{f:05d}.png"
            sc.render.filepath = str(p)
            bpy.ops.render.render(write_still=True)
            files.append(p)
            frames.append(f)
    sc.render.resolution_percentage, sc.render.filepath = old_pct, old_path
    sc.frame_set(old_frame)
    # contact sheet via numpy (Blender's python has no Pillow)
    arrs = []
    for p in files:
        img = bpy.data.images.load(str(p))
        w, h = img.size
        a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
        arrs.append(a)
        bpy.data.images.remove(img)
    sheet_path = out / f"{name}_contact.png"
    if arrs:
        h, w = arrs[0].shape[:2]
        cols = per_shot if per_shot > 0 else 3
        rows = math.ceil(len(arrs) / cols)
        sheet = np.ones((rows * h, cols * w, 4), dtype=np.float32)
        for i, a in enumerate(arrs):
            r, c = divmod(i, cols)
            sheet[(rows - 1 - r) * h:(rows - r) * h, c * w:(c + 1) * w] = a  # image rows are bottom-up
        im = bpy.data.images.new("sheet", cols * w, rows * h, alpha=False)
        im.pixels.foreach_set(sheet.ravel())
        im.filepath_raw = str(sheet_path)
        im.file_format = "PNG"
        im.save()
        bpy.data.images.remove(im)
    return {"frames": frames, "files": [str(p) for p in files], "sheet": str(sheet_path)}
