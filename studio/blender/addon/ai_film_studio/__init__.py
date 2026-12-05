"""AI Film Studio add-on: add stickman-kit characters from the 3D viewport sidebar (N panel, tab "AI Film").

Panel: Add character (name, colours, face set, extras), Face (expression of the active character), Pose (quick poses).
kit.py / story.py / faces.py are bundled next to this file by `studio/blender_video.py pack-addon`.
"""
bl_info = {
    "name": "AI Film Studio",
    "author": "ai-film",
    "version": (1, 0, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > AI Film",
    "description": "Stickman kit: add characters with textured faces, extras, quick poses and expressions",
    "category": "Add Mesh",
}

import sys
from pathlib import Path

import bpy
from bpy.props import BoolProperty, EnumProperty, FloatVectorProperty, PointerProperty, StringProperty

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import kit  # noqa: E402

EXPRESSIONS = ("smile", "talk", "laugh", "shock", "smirk", "grin", "neutral", "cheer")
FACE_SETS = ("base", "muzzle", "tilak")
EXTRAS = ("hair", "crown", "halo", "garland", "armbands", "tail", "ears", "pagdi", "bow", "quiver")
POSES = {
    "stand": {},
    "wave": {"aR": ((0.30, 0.50), (0.28, 0.05)), "aL": ((0.10, -0.55), (0.08, 0))},
    "cheer": {"aL": ((0.22, 0.55), (0.22, 0.0)), "aR": ((0.22, 0.55), (0.22, 0.0))},
    "point": {"aL": ((0.62, 0.05), (0.0, -0.08)), "aR": ((0.10, -0.55), (0.08, 0))},
    "hips": {"aL": ((0.20, -0.18), (0.30, 0.0)), "aR": ((0.20, -0.18), (0.30, 0.0))},
}
_HANDLES = {}  # character name -> handle dict (this session only)


def _faces_root(props):
    p = bpy.path.abspath(props.faces_folder) if props.faces_folder else ""
    if p and Path(p).is_dir():
        return p
    bundled = HERE / "faces"
    return str(bundled) if bundled.is_dir() else None


class AIFilmProps(bpy.types.PropertyGroup):
    # Blender reads properties from __annotations__; a plain dict keeps linters from parsing the string arguments
    __annotations__ = {
        "char_name": StringProperty(name="Name", default="Hero"),
        "body_colour": FloatVectorProperty(name="Body", subtype="COLOR", size=4, min=0, max=1, default=(0.29, 0.64, 1.0, 1.0)),
        "skin_colour": FloatVectorProperty(name="Skin", subtype="COLOR", size=4, min=0, max=1, default=(1.0, 0.85, 0.7, 1.0)),
        "face_set": EnumProperty(name="Face set", items=[(f, f, "") for f in FACE_SETS], default="base"),
        "faces_folder": StringProperty(name="Faces folder", subtype="DIR_PATH", default="", description="Project assets/faces; empty uses the faces bundled with the add-on"),
        "expression": EnumProperty(name="Face", items=[(e, e, "") for e in EXPRESSIONS], default="smile"),
        "pose_name": EnumProperty(name="Pose", items=[(p, p, "") for p in POSES], default="stand"),
        "ex_hair": BoolProperty(name="hair", default=True),
        "ex_crown": BoolProperty(name="crown", default=False),
        "ex_halo": BoolProperty(name="halo", default=False),
        "ex_garland": BoolProperty(name="garland", default=False),
        "ex_armbands": BoolProperty(name="armbands", default=False),
        "ex_tail": BoolProperty(name="tail", default=False),
        "ex_ears": BoolProperty(name="ears", default=False),
        "ex_pagdi": BoolProperty(name="pagdi", default=False),
        "ex_bow": BoolProperty(name="bow", default=False),
        "ex_quiver": BoolProperty(name="quiver", default=False) ,
    }

def _hex(c):
    def to8(v):
        v = max(0.0, min(1.0, v))
        v = v * 12.92 if v <= 0.0031308 else 1.055 * (v ** (1 / 2.4)) - 0.055
        return int(round(v * 255))
    return "#%02x%02x%02x" % (to8(c[0]), to8(c[1]), to8(c[2]))


def _active_handle(context):
    o = context.active_object
    while o is not None:
        for name, h in _HANDLES.items():
            if o.name.startswith(name + "_") or o.name == name:
                return h
        o = o.parent
    return None


class AIFILM_OT_add_character(bpy.types.Operator):
    bl_idname = "aifilm.add_character"
    bl_label = "Add character"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        p = context.scene.aifilm
        extras = [e for e in EXTRAS if getattr(p, "ex_" + e)]
        root = _faces_root(p)
        if root is None:
            self.report({"ERROR"}, "No faces folder: set one or use pack-addon (bundles faces)")
            return {"CANCELLED"}
        context.scene["aifilm_faces_root"] = root
        name = p.char_name or "Hero"
        try:
            h = kit.make_character(name, _hex(p.body_colour), _hex(p.skin_colour), p.face_set, extras,
                                   1.0, tuple(context.scene.cursor.location), faces_root=root)
            kit.pose(h, context.scene.frame_current, **POSES.get(p.pose_name, {}))
            kit.face_key(h, context.scene.frame_current, p.expression)
        except Exception as e:  # report instead of a stack trace in the UI
            self.report({"ERROR"}, f"Add character failed: {e}")
            return {"CANCELLED"}
        _HANDLES[name] = h
        self.report({"INFO"}, f"Added {name}")
        return {"FINISHED"}


class AIFILM_OT_set_face(bpy.types.Operator):
    bl_idname = "aifilm.set_face"
    bl_label = "Set face (keyframe)"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        h = _active_handle(context)
        if h is None:
            self.report({"WARNING"}, "Select a character made with Add character")
            return {"CANCELLED"}
        kit.face_key(h, context.scene.frame_current, context.scene.aifilm.expression)
        return {"FINISHED"}


class AIFILM_OT_set_pose(bpy.types.Operator):
    bl_idname = "aifilm.set_pose"
    bl_label = "Pose (keyframe)"
    bl_options = {"REGISTER", "UNDO"}
    __annotations__ = {"pose": StringProperty(default="stand")}

    def execute(self, context):
        h = _active_handle(context)
        if h is None:
            self.report({"WARNING"}, "Select a character made with Add character")
            return {"CANCELLED"}
        kit.pose(h, context.scene.frame_current, **POSES.get(self.pose, {}))
        return {"FINISHED"}


class AIFILM_PT_panel(bpy.types.Panel):
    bl_label = "AI Film Studio"
    bl_idname = "AIFILM_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "AI Film"

    def draw(self, context):
        p = context.scene.aifilm
        col = self.layout.column(align=True)
        box = col.box()
        box.label(text="Add character")
        box.prop(p, "char_name")
        box.prop(p, "body_colour")
        box.prop(p, "skin_colour")
        box.prop(p, "face_set")
        box.prop(p, "faces_folder")
        g = box.grid_flow(columns=2, align=True)
        for e in EXTRAS:
            g.prop(p, "ex_" + e)
        box.operator("aifilm.add_character", icon="ADD")
        box = col.box()
        box.label(text="Face")
        box.prop(p, "expression", text="")
        box.operator("aifilm.set_face", icon="KEY_HLT")
        box = col.box()
        box.label(text="Pose")
        row = box.row(align=True)
        for n in POSES:
            row.operator("aifilm.set_pose", text=n).pose = n


CLASSES = (AIFilmProps, AIFILM_OT_add_character, AIFILM_OT_set_face, AIFILM_OT_set_pose, AIFILM_PT_panel)


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    bpy.types.Scene.aifilm = PointerProperty(type=AIFilmProps)


def unregister():
    del bpy.types.Scene.aifilm
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)
