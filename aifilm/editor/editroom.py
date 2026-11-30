"""Mann's cut as an Editroom project (`.room`), so the owner can open it on his Mac and finish it by hand.

Editroom (github.com/robbietilton/Editroom, MIT, (c) 2026 Wonder Assembly LLC) is a free macOS editor that also
serves its tools to Claude over MCP. Its project format here follows the Codable structs of Model/Project.swift and
EditorModel.swift at commit 220360a (spec: third_party/editroom/SPEC.md section 3): `{"version": 1, "project": {...}}`,
every non-optional Swift field written, uppercase UUIDs, times in seconds. No Editroom code is copied; nothing here
runs Editroom. Opening the file on a Mac is the owner's manual check.

Mapping, and what does not carry over (listed in the result's `dropped`):
- V1 holds the shots, V2 titles; A1 each shot's own sound (linked to its picture), A2 music (ducked under A1 when
  Mann ducks it, -12 dB), A3 sound effects.
- Mann overlaps two shots for a dissolve; Editroom butts them and dissolves across the cut. The cut is put in the
  middle of Mann's overlap, so the frames, the timing and the total length are the same.
- Transitions: fade/dissolve -> dissolve, fadeblack -> dipToBlack, wipe* -> wipe, others -> dissolve.
- Zoom: {mode, scale, seconds} -> transform.zoom with Mann's eased keyframes; the old {from, to} only when one end is 1.
- Grade presets -> the nearest Editroom look; captions are not written (Editroom transcribes and captions itself).
- Not carried: overlays, inserts, fx, freeze, burned subtitles, LUT files and per-clip SFX roles.

This writes a file for the owner's own Mac; it does not render, and a `.room` of an EDL the owner has not approved
is a preview only (Mann's storyboard gate still decides what is delivered)."""

import os
import uuid
from pathlib import Path

from ..core import inside, project_lock, require, write_json
from . import edl as E
from . import media

FORMAT_VERSION = 1
LOOKS = {"warm-film": "Warm film", "golden-hour": "Golden hour", "faded-vintage": "Film print", "teal-orange": "Teal and orange",
         "pastel": "Pastel", "bleach-bypass": "Bleach bypass", "bw-contrast": "Mono", "cool-night": "Cool night"}
TEXT_Y = {"top": 0.18, "center": 0.5, "bottom": 0.66}
CLIP_REQUIRED = ("id", "trackID", "kind", "start", "duration", "sourceStart", "speed", "fadeIn", "fadeOut", "gainDB", "color", "text")
ASSET_REQUIRED = ("id", "path", "name", "kind", "duration", "width", "height", "fps", "hasAudio")
PROJECT_REQUIRED = ("width", "height", "fps", "settingsLocked", "videoTracks", "audioTracks", "clips", "assets")
EPS = 1e-6


def new_id(seed=None):
    """An uppercase UUID; with a seed, the same id on every export (a re-export diffs cleanly)."""
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "aifilm-editroom:" + seed) if seed else uuid.uuid4()).upper()


def rgba(r, g, b, a=1.0):
    return {"r": r, "g": g, "b": b, "a": a}


def text_block(string="", y=0.5, size=110):
    return {"string": string, "fontName": "Helvetica", "bold": bool(string), "size": size, "color": rgba(1, 1, 1), "x": 0.5, "y": y}


def base_clip(seed, track, kind, start, duration, source_start=0.0, speed=1.0, asset=None):
    clip = {"id": new_id(seed), "trackID": track, "kind": kind, "start": round(start, 4), "duration": round(duration, 4),
            "sourceStart": round(source_start, 4), "speed": speed, "fadeIn": 0.0, "fadeOut": 0.0, "gainDB": 0.0,
            "color": rgba(0.16, 0.16, 0.2), "text": text_block()}
    if asset:
        clip["assetID"] = asset
    return clip


def transition_kind(mann_kind):
    if mann_kind == "fadeblack":
        return "dipToBlack"
    return "wipe" if mann_kind.startswith("wipe") else "dissolve"


def zoom_transform(zoom, length, dropped, cid):
    if not zoom:
        return None
    if "mode" in zoom:
        scale = float(zoom.get("scale", 1.15))
        p1, p2, p3, p4 = E.zoom_points(zoom["mode"], length, zoom.get("seconds"))
        fx, fy = zoom.get("focus", [0.5, 0.5])
        span = scale - 1
        mode = {"in": "in", "out": "out", "inout": "inOut"}[zoom["mode"]]
        return {"scale": scale, "x": round(-(fx - 0.5) * span, 4), "y": round(-(fy - 0.5) * span, 4),
                "zoom": {"mode": mode, "p1": round(p1, 4), "p2": round(p2, 4), "p3": round(p3, 4), "p4": round(p4, 4), "smooth": True}}
    z0, z1 = float(zoom.get("from", 1.0)), float(zoom.get("to", 1.0))
    if z0 == 1.0 and z1 > 1.0:
        return {"scale": z1, "x": 0.0, "y": 0.0, "zoom": {"mode": "in", "p1": 0.0, "p2": length, "p3": length, "p4": length, "smooth": False}}
    if z1 == 1.0 and z0 > 1.0:
        return {"scale": z0, "x": 0.0, "y": 0.0, "zoom": {"mode": "out", "p1": 0.0, "p2": 0.0, "p3": 0.0, "p4": length, "smooth": False}}
    if z0 == z1 and z0 > 1.0:
        return {"scale": z0, "x": 0.0, "y": 0.0}
    if z0 != z1:
        dropped.append("{}: zoom {} -> {} (both ends above 1) has no Editroom form; left out".format(cid, z0, z1))
    return None


def asset_for(root, rel, kind, assets, mac_root):
    if rel in assets:
        return assets[rel]["id"]
    info = media.probe(inside(root, rel))
    path = (mac_root.rstrip("/") + "/" + rel) if mac_root else str(inside(root, rel))
    assets[rel] = {"id": new_id("asset:" + rel), "path": path, "relativePath": rel, "name": Path(rel).name, "kind": kind,
                   "duration": round(info["duration"], 4), "width": int(info.get("width") or 0), "height": int(info.get("height") or 0),
                   "fps": float(info.get("fps") or 0), "hasAudio": bool(info["has_audio"])}
    return assets[rel]["id"]


def build(root, edl, mac_root=None):
    """The `.room` document for this EDL, and the list of things it could not carry over."""
    root = Path(root)
    fmt = edl["format"]
    fps = float(fmt.get("fps", 30))
    rows, total = E.timeline(edl)
    dropped, assets, clips = [], {}, []
    V1, V2, A1, A2, A3 = (new_id(t) for t in ("track:V1", "track:V2", "track:A1", "track:A2", "track:A3"))
    audio = edl.get("audio", {})
    keep = audio.get("keep_source", True)
    clip_list = edl["clips"]
    # cut points: the middle of each of Mann's overlaps
    halves = [0.0] + [E.transition(c)[1] / 2.0 for c in clip_list[1:]] + [0.0]
    for i, (row, clip) in enumerate(zip(rows, clip_list)):
        cid, speed = clip["id"], float(clip.get("speed", 1.0))
        head, tail = halves[i], halves[i + 1]
        start = row["start"] + head
        length = (clip["out"] - clip["in"]) / speed
        dur = length - head - tail
        src_in = clip["in"] + head * speed
        aid = asset_for(root, edl["sources"][clip["source"]], "video", assets, mac_root)
        link = new_id("link:" + cid)
        pic = base_clip("clip:" + cid, V1, "video", start, dur, src_in, speed, aid)
        pic["linkID"] = link
        kind, tdur = E.transition(clip)
        if i and kind != "cut":
            pic["transitionIn"] = {"kind": transition_kind(kind), "duration": round(tdur, 4)}
            if transition_kind(kind) == "dissolve" and kind not in ("fade", "dissolve"):
                dropped.append("{}: transition {} becomes a dissolve".format(cid, kind))
        transform = zoom_transform(clip.get("zoom"), length, dropped, cid)
        if transform:
            pic["transform"] = transform
        grade = clip.get("grade") or (edl.get("grade") or {}).get("preset")
        if grade and grade != "neutral":
            if grade in LOOKS:
                pic["grade"] = {"look": LOOKS[grade], "lookIntensity": 1.0}
            else:
                dropped.append("{}: grade {} has no Editroom look; left ungraded".format(cid, grade))
        clips.append(pic)
        if keep and assets[edl["sources"][clip["source"]]]["hasAudio"] and 0.25 <= speed <= 4:
            snd = base_clip("sound:" + cid, A1, "audio", start, dur, src_in, speed, aid)
            snd.update(linkID=link, gainDB=float(audio.get("source_gain_db", 0)))
            clips.append(snd)
        for k, text in enumerate(E.as_list(clip.get("text"))):
            t = base_clip("text:{}:{}".format(cid, k), V2, "text", row["start"], row["duration"])
            t["text"] = text_block(text["value"], TEXT_Y.get(text.get("position", "bottom"), 0.66),
                                   110 if text.get("role") in (None, "title", "headline") else 72)
            clips.append(t)
        for what in ("inserts", "fx", "freeze"):
            if clip.get(what):
                dropped.append("{}: {} not carried over".format(cid, what))
    music = audio.get("music")
    tracks_audio = [{"id": A1, "kind": "audio"}]
    if music:
        mid = asset_for(root, music["file"], "audio", assets, mac_root)
        loop = assets[music["file"]]["duration"]
        offset = float(music.get("start", 0)) % loop if loop else 0.0
        at, n = 0.0, 0
        while at < total - EPS and loop > EPS:
            piece = min(loop - offset, total - at)
            m = base_clip("music:{}".format(n), A2, "audio", at, piece, offset, 1.0, mid)
            m["gainDB"] = float(music.get("gain_db", -16))
            clips.append(m)
            at, offset, n = at + piece, 0.0, n + 1
        music_clips = [c for c in clips if c["trackID"] == A2]
        if music_clips:
            music_clips[-1]["fadeOut"] = round(min(float(music.get("fade_out", 1.5)), music_clips[-1]["duration"]), 4)
        track = {"id": A2, "kind": "audio"}
        if music.get("duck", True) and keep:
            track.update(duckUnder=A1, duckDB=-12.0)
        tracks_audio.append(track)
    sfx = audio.get("sfx", [])
    if sfx:
        for n, s in enumerate(sfx):
            sid = asset_for(root, s["file"], "audio", assets, mac_root)
            length = min(assets[s["file"]]["duration"], max(total - float(s["at"]), 0))
            if length > EPS:
                c = base_clip("sfx:{}".format(n), A3, "audio", float(s["at"]), length, 0.0, 1.0, sid)
                c["gainDB"] = float(s.get("gain_db", 0))
                clips.append(c)
        tracks_audio.append({"id": A3, "kind": "audio"})
    for what in ("overlays", "subtitles"):
        if edl.get(what):
            dropped.append("{} not carried over (Editroom captions from its own transcript: set_captions)".format(what)
                           if what == "subtitles" else "overlays not carried over")
    if (edl.get("grade") or {}).get("lut"):
        dropped.append("LUT {} not carried over (load it in Editroom's grade panel)".format(edl["grade"]["lut"]))
    video_tracks = [{"id": V1, "kind": "video"}] + ([{"id": V2, "kind": "video"}] if any(c["trackID"] == V2 for c in clips) else [])
    project = {"width": int(fmt["width"]), "height": int(fmt["height"]), "fps": fps, "settingsLocked": False,
               "videoTracks": video_tracks, "audioTracks": tracks_audio, "clips": clips, "assets": list(assets.values()),
               "exportName": edl.get("title", "Mann edit")}
    doc = {"version": FORMAT_VERSION, "project": project}
    check(doc)
    return doc, dropped


def check(doc):
    """What Editroom needs to decode the file: required keys, known ids, and no two clips overlapping on one track."""
    require(doc.get("version") == FORMAT_VERSION and isinstance(doc.get("project"), dict), "room: needs version 1 and a project")
    p = doc["project"]
    for key in PROJECT_REQUIRED:
        require(key in p, "room: project is missing " + key)
    tracks = {t["id"] for t in p["videoTracks"] + p["audioTracks"]}
    asset_ids = set()
    for a in p["assets"]:
        missing = [k for k in ASSET_REQUIRED if k not in a]
        require(not missing, "room: asset {} is missing {}".format(a.get("name"), missing))
        asset_ids.add(a["id"])
    by_track = {}
    for c in p["clips"]:
        missing = [k for k in CLIP_REQUIRED if k not in c]
        require(not missing, "room: clip {} is missing {}".format(c.get("id"), missing))
        require(c["trackID"] in tracks, "room: clip {} is on an unknown track".format(c["id"]))
        require(c["kind"] == "text" or c.get("assetID") in asset_ids, "room: clip {} points at an unknown asset".format(c["id"]))
        require(c["duration"] > EPS, "room: clip {} has no length".format(c["id"]))
        by_track.setdefault(c["trackID"], []).append((c["start"], c["start"] + c["duration"], c["id"]))
    for spans in by_track.values():
        spans.sort()
        for (a0, a1, aid), (b0, b1, bid) in zip(spans, spans[1:]):
            require(b0 >= a1 - 1e-3, "room: clips {} and {} overlap on one track".format(aid, bid))
    return True


def export(root, out=None, mac_root=None):
    """Write <project>/editroom/<slug>.room (or `out`) from edl.json. Returns {"file", "clips", "dropped", "approved"}."""
    root = Path(root).resolve()
    with project_lock(root):
        edl = E.load(root)
        E.validate(root, edl)
        doc, dropped = build(root, edl, mac_root=mac_root)
        out = Path(out).resolve() if out else root / "editroom" / "{}.room".format(root.name)
        require(out.suffix in (".room", ".cutplay"), "the Editroom file must end in .room")
        out.parent.mkdir(parents=True, exist_ok=True)
        # Editroom falls back to relativePath, read from the project file's folder: make it relative to the file
        for a in doc["project"]["assets"]:
            a["relativePath"] = os.path.relpath(str(root / a["relativePath"]), str(out.parent))
        write_json(out, doc)
        return {"file": str(out), "clips": len(doc["project"]["clips"]), "dropped": dropped, "approved": bool(E.approved(root, edl))}


__all__ = ["build", "check", "export"]
