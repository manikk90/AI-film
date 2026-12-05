"""Cute 3D stickman kit for Blender 4.x, built only from code (no imported assets).

A character is a bean body + a big round head with a toon outline (Solidify shell, black emission, back faces culled),
a face plane with 8 switchable PNG expressions, and noodle arms/legs (NURBS curves) ending in ball hands and feet.

    import kit
    c = kit.make_character("Bean", "#4aa3ff", "#ffd9b3", face_set="base", extras=["spiky"], location=(0, 0, 0))
    kit.pose(c, 1, aL=((0.15, -0.5), (0.1, 0)), aR=((0.4, 0.5), (0.25, 0.1)))
    kit.face_key(c, 1, "smile")

This module needs bpy. Pure helpers (EXPRESSIONS, limb maths) work without it so tests can import it.
Conventions: the character faces local -Y (toward a default front camera). Arm/leg `end` = (x, z) of the hand or foot
relative to its shoulder/hip; x positive = away from the body, z positive = up; an optional third value is forward.
`bend` = (x, z[, forward]) offset of the middle point from the straight line, same convention.
Rule: every bmesh primitive gets bm.loops.layers.uv.new() before calc_uvs=True, or textures render flat (see uv_report).
"""
from __future__ import annotations

import math
import os
import sys
import tempfile
from pathlib import Path

try:
    import bpy
    import bmesh
    from mathutils import Matrix, Vector
except ImportError:  # pure helpers still importable (tests)
    bpy = None

EXPRESSIONS = ("smile", "talk", "laugh", "shock", "smirk", "grin", "neutral", "cheer")
HAIR_STYLES = ("spiky", "bun", "long", "jata_bun")
EXTRA_KINDS = ("hair", "crown", "halo", "garland", "armbands", "tail", "ears", "turban", "pagdi", "bow", "quiver")
EARS = ("round", "monkey")

# geometry (metres, character facing -Y, feet on z=0)
BODY_SCALE = (0.30, 0.25, 0.42)
BODY_Z = 0.85
HEAD_R = 0.40
HEAD_Z = 1.62
SHOULDER = (0.27, 0.0, 1.06)
HIP = (0.12, 0.0, 0.52)
LIMB_R = 0.045
BALL_R = {"hand": 0.085, "foot": 0.10}
REST = {"arm": ((0.12, -0.55), (0.07, 0.0)), "leg": ((0.0, -0.45), (0.0, 0.0))}
OUTLINE = 0.02


# ----------------------------------------------------------------------------- pure helpers
def hex_rgba(c, a=1.0):
    if isinstance(c, (tuple, list)):
        return tuple(c) + (a,) if len(c) == 3 else tuple(c)
    c = c.lstrip("#")
    lin = [int(c[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in lin]  # sRGB -> linear
    return (lin[0], lin[1], lin[2], a)


def darken(c, k):
    r = hex_rgba(c)
    return (r[0] * k, r[1] * k, r[2] * k, 1.0)


def limb_points(kind, side, end=None, bend=None, scale=1.0):
    """Three control points (x, y, z) of a limb in the character's local space.
    side: +1 = character's left (+X), -1 = right. end/bend as in the module doc. Pure maths, no bpy."""
    base = SHOULDER if kind == "arm" else HIP
    r_end, r_bend = REST[kind]
    end = end if end is not None else r_end
    bend = bend if bend is not None else r_bend
    ex, ez = end[0], end[1]
    ef = end[2] if len(end) > 2 else 0.0
    bx, bz = bend[0], bend[1]
    bf = bend[2] if len(bend) > 2 else 0.0
    sx = base[0] * side
    s = (sx, base[1], base[2])
    e = (sx + ex * side, base[1] - ef, base[2] + ez)
    m = ((s[0] + e[0]) / 2 + bx * side, (s[1] + e[1]) / 2 - bf, (s[2] + e[2]) / 2 + bz)
    return [s, m, e]


def expr_index(expr):
    if expr not in EXPRESSIONS:
        raise ValueError(f"unknown expression {expr!r}; valid: {', '.join(EXPRESSIONS)}")
    return EXPRESSIONS.index(expr)


def lipflap_keys(words, fps, gap=0.12, long_word=0.38, step=0.19):
    """[(frame, expression)] for lipflap: talk from each word start, neutral at its end (or when a gap > `gap`
    follows); words longer than `long_word` re-flap every `step` seconds. words: [{'start','end'}, ...] seconds."""
    keys = []
    for w in words:
        s, e = float(w["start"]), float(w["end"])
        t = s
        keys.append((round(t * fps), "talk"))
        if e - s > long_word:
            t += step
            toggle = False
            while t < e - 0.08:
                keys.append((round(t * fps), "neutral" if not toggle else "talk"))
                toggle = not toggle
                t += step / 2 if not toggle else step
            if toggle:
                keys.append((round((e - 0.08) * fps), "talk"))
        keys.append((round(e * fps), "neutral"))
    out = {}
    for f, x in keys:  # later key on the same frame wins
        out[f] = x
    return sorted(out.items())


# ----------------------------------------------------------------------------- bpy helpers
def _need_bpy():
    if bpy is None:
        raise RuntimeError("kit.py needs Blender's python (bpy): run it with `blender -b -P ...`")


def _link(obj, parent=None, coll=None):
    coll = coll or bpy.context.scene.collection
    coll.objects.link(obj)
    if parent is not None:
        obj.parent = parent
    return obj


def new_mesh_obj(name, bm, mat=None, parent=None, smooth=True):
    """bmesh -> mesh object. Every primitive must have gone through `_uv_bm` first."""
    for f in bm.faces:
        f.smooth = smooth
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    if mat is not None:
        me.materials.append(mat)
    return _link(obj, parent)


def _uv_bm():
    """New bmesh with a UV layer already created (the rule: create it BEFORE calc_uvs=True)."""
    bm = bmesh.new()
    bm.loops.layers.uv.new()
    return bm


def uv_sphere(name, radius, mat=None, parent=None, scale=(1, 1, 1), loc=(0, 0, 0), segs=32, rings=16):
    bm = _uv_bm()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=radius, calc_uvs=True)
    if tuple(scale) != (1, 1, 1):
        sm = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
        bmesh.ops.transform(bm, matrix=sm, verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return new_mesh_obj(name, bm, mat, parent)


def cone(name, r1, r2, depth, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), segs=16):
    bm = _uv_bm()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth,
                          calc_uvs=True)
    rm = Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(loc)) @ rm, verts=bm.verts)
    return new_mesh_obj(name, bm, mat, parent)


def torus(name, major, minor, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), maj_seg=40, min_seg=10):
    """Torus built with bmesh (UVs included): ring of circles swept around Z."""
    bm = _uv_bm()
    uv = bm.loops.layers.uv.active
    verts = []
    for i in range(maj_seg):
        a = 2 * math.pi * i / maj_seg
        ring = []
        for j in range(min_seg):
            b = 2 * math.pi * j / min_seg
            r = major + minor * math.cos(b)
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), minor * math.sin(b))))
        verts.append(ring)
    for i in range(maj_seg):
        for j in range(min_seg):
            i2, j2 = (i + 1) % maj_seg, (j + 1) % min_seg
            f = bm.faces.new((verts[i][j], verts[i2][j], verts[i2][j2], verts[i][j2]))
            for loop, (u, v) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                loop[uv].uv = (u / maj_seg, v / min_seg)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sm = Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
    rm = Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(loc)) @ rm @ sm, verts=bm.verts)
    return new_mesh_obj(name, bm, mat, parent)


def cap_mesh(name, radius, keep, mat=None, parent=None, loc=(0, 0, 0)):
    """UV sphere with the vertices for which keep(x, y, z) is False removed: an open shell used for hair."""
    bm = _uv_bm()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=radius, calc_uvs=True)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(*v.co)], context="VERTS")
    bmesh.ops.translate(bm, vec=Vector(loc), verts=bm.verts)
    return new_mesh_obj(name, bm, mat, parent)


def uv_report(objs):
    """{name: has_uv_layer} for the mesh objects given: the unit check for the UV rule."""
    return {o.name: bool(o.data.uv_layers) for o in objs if o.type == "MESH"}


def make_mat(name, colour, rough=0.7, metallic=0.0, emission=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = hex_rgba(colour) if not isinstance(colour, tuple) or len(colour) == 3 else colour
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metallic
    if emission:
        b.inputs["Emission Color"].default_value = hex_rgba(emission)
        b.inputs["Emission Strength"].default_value = 1.0
    m.diffuse_color = b.inputs["Base Color"].default_value
    return m


def outline_mat():
    m = bpy.data.materials.get("AIFilm_Outline")
    if m:
        return m
    m = bpy.data.materials.new("AIFilm_Outline")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0, 0, 0, 1)
    em.inputs["Strength"].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    m.diffuse_color = (0, 0, 0, 1)
    return m


def add_outline(obj, thickness=OUTLINE):
    """Cartoon outline: Solidify shell, normals flipped, shell faces on a black emission material with
    backface culling on, so only the rim beyond the silhouette shows."""
    data = obj.data
    if len(data.materials) == 0:
        data.materials.append(make_mat(obj.name + "_m", "#cccccc"))
    data.materials.append(outline_mat())
    md = obj.modifiers.new("Outline", "SOLIDIFY")
    md.thickness = thickness
    md.offset = 1.0
    md.use_flip_normals = True
    md.material_offset = len(data.materials) - 1 - 0
    md.use_rim = True
    md.material_offset_rim = len(data.materials) - 1
    return md


# ----------------------------------------------------------------------------- animation helpers (4.x slotted actions)
def _fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    act = ad.action
    try:
        fcs = list(act.fcurves)
        if fcs:
            return fcs
    except Exception:
        pass
    out = []
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out.extend(cb.fcurves)
    except Exception:
        pass
    return out


def set_interp(idb, interp="CONSTANT", match=None):
    for fc in _fcurves(idb):
        if match and match not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = interp


# ----------------------------------------------------------------------------- face material
_FACE_CACHE = {}


def default_faces_root():
    r = None
    try:
        r = bpy.context.scene.get("aifilm_faces_root")
    except Exception:
        pass
    r = r or os.environ.get("AIFILM_FACES_ROOT")
    if r:
        return Path(r)
    here = Path(__file__).resolve().parent
    try:
        sys.path.insert(0, str(here))
        import faces  # noqa: WPS433 (needs Pillow; Blender's python usually has none)
        tmp = Path(tempfile.mkdtemp(prefix="aifilm_faces_"))
        return tmp
    except Exception:
        return None


def _face_dir(faces_root, face_set):
    root = Path(faces_root) if faces_root else default_faces_root()
    if root is not None:
        root = Path(os.path.abspath(str(root)))  # a relative path would resolve against the .blend folder later
    if root is None:
        raise RuntimeError("no faces folder: run `blender_video.py faces <slug>` or set scene['aifilm_faces_root']")
    d = root / face_set
    if not all((d / f"{e}.png").exists() for e in EXPRESSIONS):
        try:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import faces
            faces.generate(root, face_set)
        except Exception as exc:
            raise RuntimeError(f"face set {face_set!r} missing in {root}: run `blender_video.py faces <slug> --set {face_set}`") from exc
    return d


def face_material(name, face_dir):
    m = bpy.data.materials.new(name + "_face")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (1400, 0)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.location = (1100, 0)
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Specular IOR Level"].default_value = 0.1
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    val = nt.nodes.new("ShaderNodeValue")
    val.name = val.label = "ExprValue"
    val.location = (-700, 0)
    val.outputs[0].default_value = 0.0
    col = alpha = None
    for i, e in enumerate(EXPRESSIONS):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.location = (-300, 400 - 220 * i)
        img = bpy.data.images.load(str(Path(face_dir) / f"{e}.png"), check_existing=True)
        if not img.packed_file:
            img.pack()  # the .blend carries its faces; moving the project cannot break them
        img.alpha_mode = "STRAIGHT"
        tex.image = img
        tex.extension = "CLIP"
        tex.interpolation = "Linear"
        if i == 0:
            col, alpha = tex.outputs["Color"], tex.outputs["Alpha"]
            continue
        cmp_ = nt.nodes.new("ShaderNodeMath")
        cmp_.operation = "COMPARE"
        cmp_.inputs[1].default_value = float(i)
        cmp_.inputs[2].default_value = 0.5
        cmp_.location = (100, 400 - 220 * i)
        nt.links.new(val.outputs[0], cmp_.inputs[0])
        mc = nt.nodes.new("ShaderNodeMix")
        mc.data_type = "RGBA"
        mc.location = (400, 400 - 220 * i)
        nt.links.new(cmp_.outputs[0], mc.inputs["Factor"])
        nt.links.new(col, mc.inputs["A"])
        nt.links.new(tex.outputs["Color"], mc.inputs["B"])
        ma = nt.nodes.new("ShaderNodeMix")
        ma.data_type = "FLOAT"
        ma.location = (700, 400 - 220 * i)
        nt.links.new(cmp_.outputs[0], ma.inputs["Factor"])
        nt.links.new(alpha, ma.inputs["A"])
        nt.links.new(tex.outputs["Alpha"], ma.inputs["B"])
        col, alpha = mc.outputs["Result"], ma.outputs["Result"]
    nt.links.new(col, bsdf.inputs["Base Color"])
    nt.links.new(alpha, bsdf.inputs["Alpha"])
    for t in [n for n in nt.nodes if n.type == "TEX_IMAGE"]:
        pass
    return m, val


# ----------------------------------------------------------------------------- limbs
def _make_limb(name, kind, side, parent, mat):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = LIMB_R
    cu.bevel_resolution = 4
    cu.resolution_u = 14
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(2)
    sp.order_u = 3
    sp.use_endpoint_u = True
    sp.resolution_u = 14
    pts = limb_points(kind, side)
    for p, c in zip(sp.points, pts):
        p.co = (c[0], c[1], c[2], 1.0)
    cu.materials.append(mat)
    obj = bpy.data.objects.new(name, cu)
    _link(obj, parent)
    add_outline(obj, 0.012)
    return obj


def _ball(name, kind, parent, mat, pos):
    o = uv_sphere(name, BALL_R[kind], mat, parent, loc=(0, 0, 0), segs=24, rings=12)
    o.location = pos
    add_outline(o, OUTLINE * 0.8)
    return o


# ----------------------------------------------------------------------------- character
def make_character(name, body_colour="#4aa3ff", skin_colour="#ffd9b3", face_set="base", extras=(), scale=1.0,
                   location=(0, 0, 0), faces_root=None, hair_colour=None):
    """Build one character and return a handle dict. extras: list of kind strings or dicts
    {'kind': 'hair', 'style': 'spiky', 'colour': '#222'}. Names are prefixed with the character name."""
    _need_bpy()
    body_m = make_mat(name + "_body", body_colour, 0.55)
    skin_m = make_mat(name + "_skin", skin_colour, 0.6)
    leg_m = make_mat(name + "_leg", darken(body_colour, 0.55), 0.6)
    root = bpy.data.objects.new(name, None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.3
    _link(root)
    torso = bpy.data.objects.new(name + "_torso", None)
    torso.empty_display_size = 0.1
    _link(torso, root)
    body = uv_sphere(name + "_Body", 1.0, body_m, torso, scale=BODY_SCALE, loc=(0, 0, BODY_Z))
    add_outline(body)
    head = uv_sphere(name + "_Head", HEAD_R, skin_m, torso, loc=(0, 0, HEAD_Z), segs=48, rings=24)
    add_outline(head)
    # face plane, wrapped onto the front of the head
    face_dir = _face_dir(faces_root, face_set)
    fmat, fval = face_material(name, face_dir)
    bm = _uv_bm()
    bmesh.ops.create_grid(bm, x_segments=24, y_segments=24, size=0.34, calc_uvs=True)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 2, 3, "X"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=Vector((0, -0.62, HEAD_Z - 0.02)), verts=bm.verts)
    face = new_mesh_obj(name + "_Face", bm, fmat, torso)
    sw = face.modifiers.new("Wrap", "SHRINKWRAP")
    sw.target = head
    sw.wrap_method = "PROJECT"
    sw.use_project_y = True
    sw.use_negative_direction = True
    sw.use_positive_direction = True
    sw.cull_face = "OFF"
    sw.offset = 0.022 + OUTLINE * 0.0
    # limbs
    limbs, balls = {}, {}
    for key, kind, side, mat in (("aL", "arm", 1, skin_m), ("aR", "arm", -1, skin_m),
                                 ("lL", "leg", 1, leg_m), ("lR", "leg", -1, leg_m)):
        parent = torso if kind == "arm" else root
        limbs[key] = _make_limb(f"{name}_{key}", kind, side, parent, mat)
        end = limb_points(kind, side)[2]
        balls[key] = _ball(f"{name}_{key}_end", "hand" if kind == "arm" else "foot", parent, mat, end)
    c = {"name": name, "root": root, "torso": torso, "body": body, "head": head, "face": face, "face_mat": fmat,
         "expr_node": fval, "limbs": limbs, "balls": balls, "extras": [], "face_set": face_set, "scale": scale,
         "body_colour": body_colour, "skin_colour": skin_colour, "hair_colour": hair_colour}
    root.location = location
    root.scale = (scale, scale, scale)
    for ex in extras or ():
        if isinstance(ex, str):
            ex = {"kind": ex}
        kw = {k: v for k, v in ex.items() if k not in ("kind", "colour")}
        add_extra(c, ex["kind"], ex.get("colour"), **kw)
    face_key(c, 1, "neutral")
    pose(c, 1)
    return c


def _store(c, objs, kind):
    c["extras"].append({"kind": kind, "objects": list(objs)})
    return objs


def add_extra(c, kind, colour=None, **kw):
    """Add an accessory. kinds: hair (style=spiky|bun|long|jata_bun), crown, halo, garland, armbands, tail,
    ears (style=round|monkey), turban / pagdi, bow, quiver."""
    _need_bpy()
    n, torso, head = c["name"], c["torso"], c["head"]
    objs = []
    if kind == "hair":
        style = kw.get("style", "spiky")
        if style not in HAIR_STYLES:
            raise ValueError(f"unknown hair style {style!r}; valid: {', '.join(HAIR_STYLES)}")
        m = make_mat(f"{n}_hair", colour or c.get("hair_colour") or "#2b1b12", 0.5)
        hz = HEAD_Z
        if style == "spiky":
            cap = cap_mesh(f"{n}_hair_cap", HEAD_R + 0.03, lambda x, y, z: z > 0.20 or (y > 0.05 and z > -0.1), m, torso, (0, 0.01, hz))
            objs.append(cap)
            for i in range(7):
                a = math.pi * (0.1 + 0.8 * i / 6)
                x, z = math.cos(a) * 0.30, math.sin(a) * 0.30
                k = cone(f"{n}_spike{i}", 0.075, 0.0, 0.26, m, torso, (x, 0.02, hz + 0.18 + z * 0.9),
                         (0, -(math.pi / 2 - a) * 0.9 + 0.0, 0))
                objs.append(k)
        elif style in ("bun", "jata_bun"):
            cap = cap_mesh(f"{n}_hair_cap", HEAD_R + 0.025, lambda x, y, z: z > 0.17 or (y > 0.0 and z > -0.18), m, torso, (0, 0.012, hz))
            objs.append(cap)
            bz = hz + HEAD_R + (0.16 if style == "bun" else 0.20)
            objs.append(uv_sphere(f"{n}_bun", 0.17 if style == "bun" else 0.20, m, torso, loc=(0, 0.02, bz), scale=(1, 1, 0.95) if style == "bun" else (1, 1, 1.15)))
            if style == "jata_bun":  # wrapped coil rings + a loose strand
                objs.append(torus(f"{n}_coil1", 0.19, 0.04, m, torso, (0, 0.02, bz - 0.04)))
                objs.append(torus(f"{n}_coil2", 0.17, 0.035, m, torso, (0, 0.02, bz + 0.07)))
                objs.append(uv_sphere(f"{n}_strand", 0.06, m, torso, loc=(0.30, 0.18, hz - 0.18), scale=(0.7, 0.7, 2.4)))
        elif style == "long":
            cap = cap_mesh(f"{n}_hair_cap", HEAD_R + 0.03, lambda x, y, z: z > 0.17 or (y > -0.05 and z > -0.30), m, torso, (0, 0.012, hz))
            objs.append(cap)
            objs.append(uv_sphere(f"{n}_hair_back", 0.34, m, torso, loc=(0, 0.27, hz - 0.35), scale=(0.95, 0.45, 1.5)))
        for o in objs:
            add_outline(o, 0.012)
    elif kind == "crown":
        m = make_mat(f"{n}_crown", colour or "#f2c230", 0.35, 0.35)
        base = cone(f"{n}_crown_band", 0.33, 0.37, 0.14, m, torso, (0, 0, HEAD_Z + 0.36), segs=24)
        objs.append(base)
        for i in range(6):
            a = 2 * math.pi * i / 6
            objs.append(cone(f"{n}_crown_pt{i}", 0.07, 0.0, 0.20, m, torso,
                             (math.cos(a) * 0.30, math.sin(a) * 0.30, HEAD_Z + 0.52)))
        objs.append(uv_sphere(f"{n}_crown_gem", 0.05, make_mat(f"{n}_gem", "#d4301f", 0.2), torso, loc=(0, -0.35, HEAD_Z + 0.37)))
        for o in objs[:-1]:
            add_outline(o, 0.012)
    elif kind == "halo":
        m = make_mat(f"{n}_halo", colour or "#ffe27a", 0.3, emission=colour or "#ffd34a")
        objs.append(torus(f"{n}_halo", 0.30, 0.03, m, torso, (0, 0.02, HEAD_Z + 0.62), rot=(math.radians(80), 0, 0)))
    elif kind == "garland":
        m = make_mat(f"{n}_garland", colour or "#ff7a1a", 0.5)
        objs.append(torus(f"{n}_garland", 0.27, 0.06, m, torso, (0, 0, SHOULDER[2] + 0.02), scale=(1.0, 0.95, 1.0)))
        objs.append(torus(f"{n}_garland_v", 0.20, 0.05, m, torso, (0, -0.11, SHOULDER[2] - 0.16), rot=(math.radians(60), 0, 0), scale=(1, 1, 1)))
        for o in objs:
            add_outline(o, 0.01)
    elif kind == "armbands":
        m = make_mat(f"{n}_armband", colour or "#f2c230", 0.4, 0.3)
        for side in (1, -1):
            s, mid, e = limb_points("arm", side)
            p = [s[i] + (mid[i] - s[i]) * 0.55 for i in range(3)]
            objs.append(torus(f"{n}_armband{side}", 0.075, 0.03, m, torso, p, rot=(0, math.radians(8) * side, 0)))
    elif kind == "tail":
        m = make_mat(f"{n}_tail", colour or c["skin_colour"], 0.6)
        cu = bpy.data.curves.new(f"{n}_tail", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.04
        cu.bevel_resolution = 3
        cu.use_fill_caps = True
        sp = cu.splines.new("NURBS")
        sp.points.add(4)
        sp.order_u = 4
        sp.use_endpoint_u = True
        for p, xyz in zip(sp.points, ((0, 0.20, 0.62), (0.05, 0.45, 0.55), (0.30, 0.62, 0.62), (0.45, 0.50, 0.95), (0.30, 0.40, 1.10))):
            p.co = (*xyz, 1.0)
        cu.materials.append(m)
        o = bpy.data.objects.new(f"{n}_tail", cu)
        _link(o, torso)
        add_outline(o, 0.012)
        objs.append(o)
    elif kind == "ears":
        style = kw.get("style", "round")
        if style not in EARS:
            raise ValueError(f"unknown ears style {style!r}; valid: {', '.join(EARS)}")
        m = make_mat(f"{n}_ear", colour or c["skin_colour"], 0.6)
        for side in (1, -1):
            if style == "round":
                e = uv_sphere(f"{n}_ear{side}", 0.14, m, torso, loc=(0.34 * side, 0.02, HEAD_Z + 0.26), scale=(0.55, 1, 1))
            else:
                e = uv_sphere(f"{n}_ear{side}", 0.17, m, torso, loc=(0.41 * side, 0.02, HEAD_Z + 0.02), scale=(0.6, 1, 1))
                inner = uv_sphere(f"{n}_earin{side}", 0.11, make_mat(f"{n}_earin", "#e8a98a", 0.6), torso,
                                  loc=(0.425 * side, -0.03, HEAD_Z + 0.02), scale=(0.45, 1, 1))
                objs.append(inner)
            add_outline(e, 0.012)
            objs.append(e)
    elif kind in ("turban", "pagdi"):
        m = make_mat(f"{n}_turban", colour or "#d4301f", 0.6)
        objs.append(uv_sphere(f"{n}_turban", HEAD_R + 0.05, m, torso, loc=(0, 0.01, HEAD_Z + 0.16), scale=(1.0, 1.0, 0.75)))
        objs.append(torus(f"{n}_turban_wrap1", 0.40, 0.06, m, torso, (0, 0.01, HEAD_Z + 0.20), rot=(math.radians(-8), 0, 0)))
        objs.append(torus(f"{n}_turban_wrap2", 0.36, 0.05, m, torso, (0, 0.01, HEAD_Z + 0.32), rot=(math.radians(8), 0, 0)))
        objs.append(uv_sphere(f"{n}_plume", 0.07, make_mat(f"{n}_plume", "#f2c230", 0.4, 0.3), torso, loc=(0, -0.30, HEAD_Z + 0.42), scale=(0.7, 0.7, 1.8)))
        for o in objs[:3]:
            add_outline(o, 0.012)
    elif kind == "bow":
        m = make_mat(f"{n}_bow", colour or "#7a4a22", 0.6)
        cu = bpy.data.curves.new(f"{n}_bow", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 0.025
        cu.bevel_resolution = 3
        sp = cu.splines.new("NURBS")
        sp.points.add(4)
        sp.order_u = 4
        sp.use_endpoint_u = True
        for p, xyz in zip(sp.points, ((0, 0, -0.45), (0, -0.20, -0.25), (0, -0.28, 0.0), (0, -0.20, 0.25), (0, 0, 0.45))):
            p.co = (*xyz, 1.0)
        cu.materials.append(m)
        o = bpy.data.objects.new(f"{n}_bow", cu)
        _link(o, c["balls"]["aR"])
        o.location = (0, 0, 0)
        objs.append(o)
        cs = bpy.data.curves.new(f"{n}_string", "CURVE")
        cs.dimensions = "3D"
        cs.bevel_depth = 0.006
        sps = cs.splines.new("POLY")
        sps.points.add(1)
        sps.points[0].co = (0, 0, -0.45, 1)
        sps.points[1].co = (0, 0, 0.45, 1)
        cs.materials.append(make_mat(f"{n}_bowstring", "#eeeeee", 0.5))
        so = bpy.data.objects.new(f"{n}_string", cs)
        _link(so, o)
        objs.append(so)
    elif kind == "quiver":
        m = make_mat(f"{n}_quiver", colour or "#6b3a1a", 0.7)
        q = cone(f"{n}_quiver", 0.09, 0.07, 0.62, m, torso, (0.10, 0.22, 0.98), rot=(0, math.radians(18), 0), segs=16)
        add_outline(q, 0.01)
        objs.append(q)
        sm = make_mat(f"{n}_arrow", "#d9d2c5", 0.6)
        for i in range(3):
            objs.append(cone(f"{n}_arrow{i}", 0.012, 0.012, 0.30, sm, torso, (0.10 + 0.06 * i - 0.06, 0.22, 1.36 + 0.02 * i),
                             rot=(0, math.radians(18), 0), segs=8))
    else:
        raise ValueError(f"unknown extra {kind!r}; valid: {', '.join(EXTRA_KINDS)}")
    return _store(c, objs, kind)


# ----------------------------------------------------------------------------- face + pose + motion
def face_key(c, frame, expr):
    """Key the expression at `frame` (CONSTANT interpolation: the face snaps, never blends)."""
    _need_bpy()
    v = expr_index(expr)
    node = c["expr_node"]
    node.outputs[0].default_value = float(v)
    node.outputs[0].keyframe_insert("default_value", frame=frame)
    set_interp(c["face_mat"].node_tree, "CONSTANT")
    return v


def _key_limb(c, key, frame, pts):
    cu = c["limbs"][key].data
    sp = cu.splines[0]
    for p, xyz in zip(sp.points, pts):
        p.co = (xyz[0], xyz[1], xyz[2], 1.0)
        p.keyframe_insert("co", frame=frame)
    b = c["balls"][key]
    b.location = pts[2]
    b.keyframe_insert("location", frame=frame)


def pose(c, frame, aL=None, aR=None, lL=None, lR=None):
    """Key a pose. Each limb arg = (end, bend) or None for the rest pose. end = (x, z[, forward]) relative to the
    shoulder/hip, bend = mid-point offset. Example: aR=((0.35, 0.55), (0.2, 0.1)) raises the right hand."""
    _need_bpy()
    for key, kind, side, spec in (("aL", "arm", 1, aL), ("aR", "arm", -1, aR), ("lL", "leg", 1, lL), ("lR", "leg", -1, lR)):
        end, bend = (spec if spec else (None, None))
        _key_limb(c, key, frame, limb_points(kind, side, end, bend))


def bob(c, f0, f1, amp=0.04, period=16, tilt=0.06):
    """Idle bounce of torso with a slight head tilt, keyed every half period from f0 to f1."""
    _need_bpy()
    t, i = f0, 0
    while t <= f1:
        up = i % 2 == 0
        c["torso"].location = (0, 0, amp if up else 0.0)
        c["torso"].keyframe_insert("location", frame=t)
        c["head"].rotation_euler = (0, tilt * (1 if (i // 2) % 2 == 0 else -1) * (1 if up else 0.4), 0)
        c["head"].keyframe_insert("rotation_euler", frame=t)
        t += max(period // 2, 1)
        i += 1
    c["torso"].location = (0, 0, 0)
    c["torso"].keyframe_insert("location", frame=f1)


def _polyline_len(pts):
    return sum(math.dist(pts[i][:2], pts[i + 1][:2]) for i in range(len(pts) - 1))


def walk(c, f0, f1, path, stride=0.7):
    """Walk the root along `path` ([(x, y[, z])...]) between frames f0 and f1 at constant speed, turn to face the
    way it moves, and cycle noodle legs/arms every `stride` metres per step."""
    _need_bpy()
    pts = [(p[0], p[1], p[2] if len(p) > 2 else c["root"].location.z) for p in path]
    total = _polyline_len(pts) or 1e-6
    steps = max(int(round(total / stride)), 1)
    cum = [0.0]
    for i in range(len(pts) - 1):
        cum.append(cum[-1] + math.dist(pts[i][:2], pts[i + 1][:2]))
    root = c["root"]
    prev = None
    for p, d in zip(pts, cum):
        f = f0 + (f1 - f0) * d / total
        root.location = p
        root.keyframe_insert("location", frame=f)
    for i in range(len(pts) - 1):
        dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
        ang = math.atan2(dx, -dy)
        if prev is not None:
            ang = prev + ((ang - prev + math.pi) % (2 * math.pi) - math.pi)  # shortest turn
        f = f0 + (f1 - f0) * cum[i] / total
        root.rotation_euler = (0, 0, ang)
        root.keyframe_insert("rotation_euler", frame=f)
        prev = ang
    root.rotation_euler = (0, 0, prev)
    root.keyframe_insert("rotation_euler", frame=f1)
    set_interp(root, "LINEAR")
    half = (f1 - f0) / (2 * steps)
    for k in range(2 * steps + 1):
        f = round(f0 + half * k)
        ph = 1 if k % 2 == 0 else -1
        lift = 0.14
        legL = ((0.0, -0.45 + (lift if ph > 0 else 0), 0.30 * ph), (0.0, 0.05, 0.1))
        legR = ((0.0, -0.45 + (lift if ph < 0 else 0), -0.30 * ph), (0.0, 0.05, 0.1))
        armL = ((0.10, -0.50, -0.28 * ph), (0.08, 0.02, 0.0))
        armR = ((0.10, -0.50, 0.28 * ph), (0.08, 0.02, 0.0))
        pose(c, f, aL=armL, aR=armR, lL=legL, lR=legR)
    bob(c, f0, f1, amp=0.05, period=max(int(round(half * 2)), 4), tilt=0.03)


def lipflap(c, words, fps):
    """Mouth flap from word timings: talk while a word is spoken, neutral between. words: [{'start','end'}] seconds
    (a words_final.json 'words' list works as is)."""
    keys = lipflap_keys(words, fps)
    for f, e in keys:
        face_key(c, f, e)
    return keys


def look_at_camera_offset(c, cam):
    """Rotate the root about Z to face the camera (keyless helper for blocking)."""
    d = cam.location - c["root"].location
    c["root"].rotation_euler = (0, 0, math.atan2(d.x, -d.y))


def character_objects(c):
    out = [c["root"], c["torso"], c["body"], c["head"], c["face"], *c["limbs"].values(), *c["balls"].values()]
    for e in c["extras"]:
        out.extend(e["objects"])
    return out
