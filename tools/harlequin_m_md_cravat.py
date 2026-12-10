"""Harlequin Body Type 2 (HUM_M) cravat, made in Marvelous Designer (2026-12-09): the avatar, the pieces put on, sewn
and draped, the drape measured and rendered. The pattern is drafted flat by tools/harlequin_m_md_cravat_pattern.py
(the band by moulage on the shirt's standing collar, the knot cover and blades from the board's proportions scaled to
the measured collar); nothing here shapes the cloth. Replaces the cravat generated round the body by
tools/create_harlequin_m_cravat.py, which the user rejected ("trying to 'draw' it on the model", 2026-12-09).

The construction from run-e on (the user's, 2026-12-09, after runs a-d's made-up cravat never read as a knot):
- the tie: one long piece cut as the board's "Flat Reference", a straight neckband turning at each end into a long
  blade that widens to a point; no interfacing. It wraps once round the standing collar in soft gathers (cut taller
  and, at its upper edge, longer than the collar), down to the collar's base all round (under the waistcoat's neck at
  the shoulders); its ends cross at the throat, the one from his left over (his right blade), and the blades' lower
  parts go under the waistcoat's fronts, between the shirt and the waistcoat, above its top button;
- the wrap: a short piece of the same cloth sewn into a ring round the crossing as the knot (the board's "Wrap & Tie"
  step 3), longer round its middle than at its edges so it pinches round the crossed ends; seamed at the back, tacked
  to the over end at the crossing.
How he puts it on: the tie round the collar, the ends crossed at the throat, the wrap slipped over the crossing (or
wound and sewn there), the waistcoat buttoned over the blades.
(Runs a-d: band, knot tube and two blades, a ready-tied cravat; their scripts are kept in md-cravat/run-d/.)

  python tools/harlequin_m_md_cravat.py avatar
      (Blender on the workbench, read only) the avatar MD drapes on, from the current workbench: HUM_M from 1.30 m up,
      HQM_Shirt, HQM_Collar, HQM_Waistcoat, HQM_Buttons, the largest of the 32 male heads' necks with a cap; not the old
      HQM_Cravat nor any v1_ object. Writes avatar.obj (MD: mm on import, Y up), avatar.npz (metres, a part per face)
      and body.json (the collar, the throat and the waistcoat's V, measured) under reference/game/harlequin-bt2/md-cravat/.
  python tools/harlequin_m_md_cravat.py pattern [key=value ...]
      (Blender without a file) drafts the pieces: outlines.json, seams.json, pattern.json, <piece>.obj placed round the
      neck with the flat pattern as UVs, placed.npz, measurements.json; then the pattern sheet.
  python tools/harlequin_m_md_cravat.py place tag=<name> [pd=6] [skin=1] [collision=0.5] [steps=...] [dry=1]
      In a fresh MD scene, place, sew, tack and drape on the CPU; saves the inputs, the project and the thin OBJ frames
      in md-cravat/run-<tag>/. Leaves the final drape open in MD, simulation stopped.
  python tools/harlequin_m_md_cravat.py measure tag=<name> [frame=N]
      (Blender without a file) measures a drape: sewing, settling, cover of the collar, the knot, the blades, crossings,
      the heads' jaws, the triangle count. Writes run-<tag>/measure-<frame>.json.
  python tools/harlequin_m_md_cravat.py render tag=<name> [frame=N]
      (Blender without a file) the review renders into projects/harlequin/review/bt2/cravat-md-r1/ (and the run).

MD (2025.2) must be open with the md-mcp listener on (port 7421). Method: references/marvelous-designer.md §8-9 and
pattern-drafting.md; the general steps are scripts/mdsew.py. Numbers marked [mine] are my choices, [pack] from
pieces.json, [board] proportions read off the cravat board scaled to the measured collar, [measured] off the meshes.
"""
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
D = ROOT / "reference/game/harlequin-bt2/md-cravat"
REVIEW = ROOT / "projects/harlequin/review/bt2/cravat-md-r4"      # runs a-d: cravat-md-r1, e-f: r2, g/g2: r3
# run-g on: the approved waistcoat comes into MD as frozen cloth on an outer layer, not in the avatar (the user,
# 2026-12-09: runs e-f's blades were pushed out through the avatar's waistcoat)
WAISTCOAT_ZPRJ = ROOT / "reference/game/harlequin-bt2/md-waistcoat/run-recut-r2-belt/waistcoat-md-recut-r2-belt.zprj"
WAISTCOAT_DRAPE = ROOT / "reference/game/harlequin-bt2/md-waistcoat/run-recut-r2-belt/drape-recut-r2-belt-600.obj"
DIALOG_LOG = D / "dialogs" / "md-dialogs.jsonl"                    # md_dialog_watch.py, run by the main session
WORKBENCH = ROOT / "reference/game/workbench/harlequin-m.blend"
BLENDER = ROOT / "tools/bin/blender.cmd"
PATTERN_SCRIPT = ROOT / "tools/harlequin_m_md_cravat_pattern.py"
NECK = ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz"
HEADS = ROOT / "reference/game/workbench/build-harlequin-m-cravat/heads"
CUT_Z = 1.30            # the avatar's lowest face centre (m) [mine]: 14 cm under the blades' tips
ARM_CUT = 0.26          # faces kept to this |x| (m) [mine]: past the shoulder joint (0.204), far from the cravat
PARTS = ["body", "shirt", "collar", "waistcoat", "buttons", "neck"]
OBJECTS = dict(body="HUM_M_NKD_Body_A_Mesh", shirt="HQM_Shirt", collar="HQM_Collar", waistcoat="HQM_Waistcoat",
               buttons="HQM_Buttons")
SHELLS = ("collar", "waistcoat", "buttons")    # closed, thickened shells: their faces already face out of the shell
PIECES = ["tie", "wrap"]       # run-e on; runs a-d: band, knot, blade_r, blade_l (their scripts are kept in run-d/)
STAYS = ["stay_r", "stay_l"]   # run-i: frozen strips standing in for the collar's base, the band tacked to them
MD_EMPTY = Path("C:/Program Files/Marvelous Designer Enterprise Network Offline/Preset/Project/MD/Untitled_MD.zprj")
FABRIC_DIR = Path("C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric")
SILK = "V2_Woven_Satin_1"          # black silk satin [mine: the board's sheen]
MIN_SEAM_COVER = 93


def opts(argv):
    return dict(a.split("=", 1) for a in argv if "=" in a)


def watcher_running():
    """Is the main session's md_dialog_watch.py running (a python process with it on its command line)?"""
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | Where-Object { $_.CommandLine -match "
                        "'md_dialog_watch' } | ForEach-Object { $_.ProcessId }"], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split() if x.strip().isdigit()]


def md_call(code, timeout):
    """mdsew.md without its own watcher (the main session runs one; a second copy is not wanted): the dialogs it closed
    during the call, read from its log, come back as reply["dialogs"]. Refuses to call MD while no watcher runs."""
    import mdsew
    if not watcher_running():
        raise SystemExit("The MD dialog watcher (md_dialog_watch.py) is not running: not calling MD without it.")
    n0 = len(DIALOG_LOG.read_text(encoding="utf-8").splitlines()) if DIALOG_LOG.is_file() else 0
    reply = mdsew.md(code, timeout, watch=False)
    lines = DIALOG_LOG.read_text(encoding="utf-8").splitlines() if DIALOG_LOG.is_file() else []
    if len(lines) > n0 and isinstance(reply, dict):
        reply["dialogs"] = [json.loads(x) for x in lines[n0:] if x.strip()]
    return reply


# ====================================================================================================== avatar (Blender)
def avatar_in_blender():
    import bpy
    import meshlib as ml
    import patternlib as pl

    D.mkdir(parents=True, exist_ok=True)

    def world_tris(o):
        dg = bpy.context.evaluated_depsgraph_get()
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        me.calc_loop_triangles()
        V = np.array([oe.matrix_world @ v.co for v in me.vertices])
        F = np.array([tuple(t.vertices) for t in me.loop_triangles])
        oe.to_mesh_clear()
        return V, F

    assert "HQM_Waistcoat" in bpy.data.objects and "HQM_Collar" in bpy.data.objects
    got = {p: world_tris(bpy.data.objects[n]) for p, n in OBJECTS.items()}

    # the neck: the largest of the 32 heads' necks (tools/measure_harlequin_m_neck.py), 1.56-1.72, capped flat on top
    NF = ml.NeckField(NECK)
    zs = [float(z) for z in NF.Z if 1.56 <= z <= 1.72]
    nn = 72
    ring = np.array([[NF.rad_at(z, 360 * k / nn) * math.sin(2 * math.pi * k / nn),
                      NF.cy_at(z) + NF.rad_at(z, 360 * k / nn) * math.cos(2 * math.pi * k / nn), z]
                     for z in zs for k in range(nn)])
    NV, NFc = [tuple(p) for p in ring], []
    for i in range(len(zs) - 1):
        for k in range(nn):
            a, b = i * nn + k, i * nn + (k + 1) % nn
            NFc += [[a, b, b + nn], [a, b + nn, a + nn]]
    top = ring[-nn:]
    c = len(NV)
    NV.append((0.0, float(top[:, 1].mean()), zs[-1]))
    t0 = (len(zs) - 1) * nn
    for k in range(nn):
        NFc.append([c, t0 + k, t0 + (k + 1) % nn])
    got["neck"] = (np.array(NV), np.array(NFc))

    AV, AF, part_of = [], [], []
    for part in PARTS:
        V, F = got[part]
        keep = [f for f in F if V[f].mean(0)[2] >= CUT_Z and abs(V[f].mean(0)[0]) <= ARM_CUT]
        idx = {}
        for f in keep:
            AF.append([idx.setdefault(int(i), len(AV) + len(idx)) for i in f])
            part_of.append(PARTS.index(part))
        inv = sorted(idx, key=idx.get)
        AV += [tuple(V[i]) for i in inv]
    AV, AF, part_of = np.array(AV), np.array(AF), np.array(part_of)
    # faces out: a sheet (body, shirt, neck) is turned if most of it faces the torso's axis; a closed shell keeps its
    # own winding (its inner layer faces in, as it should); each part's winding is checked for consistency
    turned, consistent = {}, {}
    for pi, part in enumerate(PARTS):
        m = part_of == pi
        T = AF[m]
        n = np.cross(AV[T[:, 1]] - AV[T[:, 0]], AV[T[:, 2]] - AV[T[:, 0]])
        cc = AV[T].mean(1)
        out = cc - np.array([0.0, float(np.median(cc[:, 1])), 0.0])
        out[:, 2] = 0
        s = float(np.sign(np.sum((n * out).sum(1))))
        if part in SHELLS:
            s = 1.0
        turned[part] = s
        if s < 0:
            AF[m] = AF[m][:, ::-1]
        dir_e = {}
        bad = 0
        for f in AF[m]:
            for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                if (a, b) in dir_e:
                    bad += 1
                dir_e[(a, b)] = 1
        consistent[part] = bad
    lines = ["o avatar", "g avatar"] + [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in AV]
    lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in AF]          # MD's frame (x, z, y): the swap mirrors
    (D / "avatar.obj").write_text("\n".join(lines) + "\n")
    np.savez(D / "avatar.npz", V=AV, F=AF, part=part_of, parts=np.array(PARTS))

    # ---- measurements [measured]: the collar by azimuth, the throat, the waistcoat's V
    cy = NF.cy_at(1.62)
    cV, cF = got["collar"]

    def radial_section(V, F, a):
        d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a))])
        nrm = np.array([d[1], -d[0]])
        s = (V[:, :2] - [0, cy]) @ nrm
        out = []
        for f in F:
            sf = s[f]
            if sf.min() > 0 or sf.max() < 0:
                continue
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if sf[i] * sf[j] < 0:
                    q = V[f[i]] + (V[f[j]] - V[f[i]]) * (sf[i] / (sf[i] - sf[j]))
                    r = (q[:2] - [0, cy]) @ d
                    if r > 0:
                        out.append((r, q[2]))
        return np.array(out)

    collar = []
    for a in range(0, 360, 5):
        S = radial_section(cV, cF, a)
        if not len(S):
            collar.append(dict(a=a))
            continue
        lo, hi = S[np.argmin(S[:, 1])], S[np.argmax(S[:, 1])]
        # the outer face: the largest radius in each 1 mm of height
        zb = np.round(S[:, 1] * 1000)
        outer = [(float(S[zb == k][:, 0].max()), k / 1000) for k in np.unique(zb)]
        outer = np.array(outer)
        collar.append(dict(a=a, z_base=round(float(lo[1]), 4), z_top=round(float(hi[1]), 4),
                           height_mm=round(1000 * float(hi[1] - lo[1]), 1),
                           r_out_base_mm=round(1000 * float(outer[0, 0]), 1), r_out_top_mm=round(1000 * float(outer[-1, 0]), 1),
                           r_in_min_mm=round(1000 * float(S[:, 0].min()), 1),
                           neck_r_base_mm=round(1000 * NF.rad_at(float(lo[1]), a), 1),
                           neck_r_top_mm=round(1000 * NF.rad_at(float(hi[1]), a), 1)))
    have = [c for c in collar if "z_base" in c]

    def arc_len(key_r, key_z):
        P = np.array([[c[key_r] / 1000 * math.sin(math.radians(c["a"])), cy + c[key_r] / 1000 * math.cos(math.radians(c["a"])),
                       c[key_z]] for c in sorted(have, key=lambda c: (c["a"] - 30) % 360)])
        return round(1000 * float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()), 1)
    fx = cV[:, 0][cV[:, 1] > cy + .04]                      # the collar's two front ends: nearest the centre front
    ends_x = [float(fx[fx < 0].max()), float(fx[fx > 0].min())]
    front_end = cV[np.argmax(cV[:, 1])]
    bV, bF = got["body"]
    wV, wF = got["waistcoat"]
    sV, sF = got["shirt"]
    v_open, throat = {}, {}
    for z in np.round(np.arange(1.42, 1.581, 0.01), 2):
        W = pl.slice_points(wV, wF, z)
        fr = W[W[:, 1] > 0.0]
        S = pl.slice_points(sV, sF, z)
        Sf = S[np.abs(S[:, 0]) < .01]
        v_open[f"{z:.2f}"] = dict(left_x_mm=round(1000 * float(fr[fr[:, 0] > 0][:, 0].min()), 1),
                                  right_x_mm=round(1000 * float(fr[fr[:, 0] < 0][:, 0].max()), 1),
                                  shirt_front_y_mm=round(1000 * float(Sf[:, 1].max()), 1) if len(Sf) else None)
    for z in np.round(np.arange(1.56, 1.6301, 0.005), 3):
        throat[f"{z:.3f}"] = dict(neck_front_y_mm=round(1000 * (NF.cy_at(z) + NF.rad_at(z, 0)), 1),
                                  neck_r_front_mm=round(1000 * NF.rad_at(z, 0), 1))
    bfront = bV[(np.abs(bV[:, 0]) < .004) & (bV[:, 1] > 0.03)]
    info = dict(units="m unless _mm", neck_centre_y=round(cy, 4),
                collar=collar,
                collar_summary=dict(open_front_between_x_mm=[round(1000 * x, 1) for x in ends_x],
                                    front_end_point=[round(float(c), 4) for c in front_end],
                                    outer_arc_base_mm=arc_len("r_out_base_mm", "z_base"),
                                    outer_arc_top_mm=arc_len("r_out_top_mm", "z_top"),
                                    height_mm_min_max=[min(c["height_mm"] for c in have), max(c["height_mm"] for c in have)]),
                throat=throat, body_top_front_z=round(float(bfront[:, 2].max()), 4),
                v_opening=v_open, faces_out=turned, winding_conflicts=consistent,
                counts={p: int((part_of == i).sum()) for i, p in enumerate(PARTS)}, vertices=len(AV))
    (D / "body.json").write_text(json.dumps(info, indent=1))
    print("OUT", json.dumps(info["collar_summary"]), json.dumps(info["counts"]), json.dumps(turned), json.dumps(consistent))


def draw_sheet():
    """The pattern sheet at 2 px per mm: every piece, each seam's two sides in one colour with its number and lengths,
    the tack in black, free edges grey, the corners, a centimetre ruler, the measurements."""
    import cv2
    J = json.loads((D / "sheet.json").read_text())
    pieces = {n: dict(order=pc["order"], edges={e: np.array(v, float) for e, v in pc["edges"].items()})
              for n, pc in J["pieces"].items()}
    S, gap, top = 2.0, 40, 40
    names = list(PIECES) + [n for n in STAYS if n in pieces]
    box = {n: (np.vstack(list(pieces[n]["edges"].values())).min(0), np.vstack(list(pieces[n]["edges"].values())).max(0)) for n in names}
    # the tie across the top, the wrap under it (and the stays beside it)
    rows = [["tie"], ["wrap"] + [n for n in STAYS if n in pieces]]
    base, y0, W = {}, top, 0
    for row in rows:
        x0 = gap
        hmax = max(box[n][1][1] - box[n][0][1] for n in row)
        for n in row:
            mn, mx = box[n]
            base[n] = (x0 - mn[0], y0 + mx[1])
            x0 += mx[0] - mn[0] + gap
        W = max(W, x0)
        y0 += hmax + 60
    H = y0 + 40 + 20 * len(J["notes"]) / S + 40
    img = np.full((int(H * S), int(W * S), 3), 255, np.uint8)
    cols = [(40, 40, 214), (180, 119, 31), (44, 160, 44), (189, 103, 148), (14, 127, 255), (75, 86, 140),
            (194, 119, 227), (127, 127, 0), (34, 189, 188)]
    colour = {}
    for k, (nm, a, b) in enumerate(J["seams"]):
        colour[tuple(a)] = colour[tuple(b)] = (cols[k % len(cols)], k + 1)

    def Tm(n, q):
        return int(round((base[n][0] + q[0]) * S)), int(round((base[n][1] - q[1]) * S))

    def plen(P):
        return float(np.linalg.norm(np.diff(np.asarray(P), axis=0), axis=1).sum())
    for n in names:
        poly = np.vstack([pieces[n]["edges"][e][:-1] for e in pieces[n]["order"]])
        cv2.fillPoly(img, [np.array([Tm(n, q) for q in poly], np.int32)], (234, 243, 247))
        for e in pieces[n]["order"]:
            P = pieces[n]["edges"][e]
            c, num = colour.get((n, e), ((150, 150, 150), None))
            cv2.polylines(img, [np.array([Tm(n, q) for q in P], np.int32)], False, c, 4 if num else 2, cv2.LINE_AA)
            cv2.circle(img, Tm(n, P[0]), 4, (0, 0, 0), -1, cv2.LINE_AA)
            mid = P[len(P) // 2]
            lab = (f"{num}: " if num else "") + f"{plen(P):.0f}"
            cv2.putText(img, lab, (Tm(n, mid)[0] + 6, Tm(n, mid)[1] + (14 if mid[1] < poly[:, 1].mean() else -6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, c if num else (90, 90, 90), 1, cv2.LINE_AA)
        cq = poly.mean(0)
        cv2.putText(img, n, (Tm(n, cq)[0] - 30, Tm(n, cq)[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2, cv2.LINE_AA)
    for t in J["tacks"]:
        for n, key in ((t["a"], "a_pts"), (t["b"], "b_pts")):
            P = np.array(t[key])                             # on the board, as the pieces are drawn
            cv2.polylines(img, [np.array([Tm(n, q) for q in P], np.int32)], False, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(img, f"tack {plen(P):.0f}", (Tm(n, P[-1])[0] + 6, Tm(n, P[-1])[1] + 4), cv2.FONT_HERSHEY_SIMPLEX,
                        0.45, (0, 0, 0), 1, cv2.LINE_AA)
    y = int((y0 - 20) * S)
    for k in range(0, 31):
        xk = int((gap + k * 10) * S)
        cv2.line(img, (xk, y), (xk, y - (16 if k % 5 == 0 else 9)), (0, 0, 0), 1)
        if k % 5 == 0:
            cv2.putText(img, f"{k}", (xk - 6, y + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.line(img, (int(gap * S), y), (int((gap + 300) * S), y), (0, 0, 0), 1)
    cv2.putText(img, "cm", (int((gap + 306) * S), y + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    lines = [f"{k + 1}: {nm}" for k, (nm, a, b) in enumerate(J["seams"])] + J["notes"]
    for k, s in enumerate(lines):
        cv2.putText(img, s, (int(gap * S), y + 50 + 20 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    Path(J["path"]).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(J["path"]), img)
    print("sheet", J["path"])


# -------------------------------------------------------------------------------------------------------- MD
MD_PROJECT = """
import os, import_api, export_api, utility_api, ApiTypes, pattern_api

def load_project(path):
    option = ApiTypes.ImportZPRJOption()
    option.bAppend = False
    if not import_api.ImportZprj(path, option):
        raise RuntimeError("Could not open " + path)
    # a loaded project comes back on the GPU solver (quality (0, 1)); simulating then raises MD's "only works with a
    # NVIDIA GeForce GTX 750" dialog and nothing moves (2026-12-09): back to the CPU solver after every load
    utility_api.SetSimulationQuality(0, 0)

def save_project(path):
    export_api.ExportZPrjW(path, False)
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        raise RuntimeError("Could not save " + path)

def check_scene():
    # another project may be open (the approved waistcoat): it is saved on disk, so it may be replaced, but never with
    # unsaved changes in it
    if utility_api.CheckZPRJForUnsavedChanges():
        raise RuntimeError("MD has unsaved changes open: " + utility_api.GetProjectFilePathW())
"""

MD_FINISH_PLACEMENT = """
if WAISTCOAT and not log.get("problem"):
    # the approved waistcoat, its garment only (its own avatar stays out), frozen on the outer layer
    n0 = pattern_api.GetPatternCount()
    wo = ApiTypes.ImportZPRJOption()
    wo.bAppend = True
    wo.bLoadGarment = True
    wo.bLoadAvatar = False
    wo.bLoadSceneAndProps = False
    wo.bLoadRenderProperties = False
    wo.bLoadCustomView = False
    wo.bLoadDisplaySettings = False
    log["waistcoat_import"] = bool(import_api.ImportZprj(WAISTCOAT, wo))
    utility_api.SetSimulationQuality(0, 0)
    n1 = pattern_api.GetPatternCount()
    log["waistcoat_patterns"] = [pattern_api.GetPatternPieceName(p) for p in range(n0, n1)]
    if n1 - n0 != WAISTCOAT_PIECES:
        log["problem"] = "The waistcoat came in with " + str(n1 - n0) + " patterns"
    for p in range(n0, n1):
        pattern_api.SetPatternFreeze(p, True)
        pattern_api.SetPatternLayer(p, WC_LAYER)
        pattern_api.SetAddlThicknessCollision(p, WC_COLLISION)
    log["waistcoat_layers"] = [pattern_api.GetPatternLayer(p) if hasattr(pattern_api, "GetPatternLayer") else None for p in range(n0, n1)]
if export_api.GetAvatarCount() != 1:
    log["problem"] = "Expected one collision avatar, found " + str(export_api.GetAvatarCount())
save_project(PLACED_PROJECT)
load_project(PLACED_PROJECT)
"""

MD_DRAPE = MD_PROJECT + """
import fabric_api, time
load_project(PLACED_PROJECT)
_names = [pattern_api.GetPatternPieceName(p) for p in range(pattern_api.GetPatternCount())]
if _names[:len(NAMES)] != NAMES or sorted(_names[len(NAMES):]) != sorted(WC_NAMES):
    raise RuntimeError("The saved placement has unexpected patterns: " + repr(_names))
for p in range(len(NAMES), len(_names)):           # the waistcoat: frozen, outer layer (again after the reload)
    pattern_api.SetPatternFreeze(p, True)
    pattern_api.SetPatternLayer(p, WC_LAYER)
    pattern_api.SetAddlThicknessCollision(p, WC_COLLISION)

def export_frame(frame):
    option = ApiTypes.ImportExportOption()
    option.bExportGarment = True
    option.bExportAvatar = False
    option.bThin = True
    option.bSingleObject = False
    option.bUnifiedUVCoordinates = False
    option.bIncludeInnerShape = False
    option.scale = 1.0
    option.axisX, option.axisY, option.axisZ = 0, 1, 2
    export_api.ExportOBJ(DRAPE + str(frame) + ".obj", option)

report = {}
try:
    groups0 = pattern_api.GetSeamlinePairGroupCount()     # the waistcoat's own
    report["waistcoat_seam_groups"] = groups0
    sewn = [pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same) for a, la, b, lb, same in PAIRS]
    if not all(sewn):
        raise RuntimeError("Rejected seams: " + repr([p for p, ok in zip(PAIRS, sewn) if not ok]))
    tacks = []
    for (pa, pts_a), (pb, pts_b) in TACKS:
        ends = []
        for panel, points in ((pa, pts_a), (pb, pts_b)):
            child = pattern_api.CreateInternalShapeWithPoints(panel, points, False)
            if child < 0:
                raise RuntimeError("Could not draw the tack on " + NAMES[panel])
            ends.extend([panel, child, 0])
            tacks.append(round(pattern_api.GetLineLength(panel, child, 0), 2))
        if not pattern_api.AddSeamlinePairGroup(*ends, True, True):
            raise RuntimeError("Could not sew the tack")
    report["tack_lengths_mm"] = tacks
    inner = []
    for pa, la, pb, pts, same in INNER:
        child = pattern_api.CreateInternalShapeWithPoints(pb, pts, False)
        if child < 0:
            raise RuntimeError("Could not draw a stitching line on " + NAMES[pb])
        if not pattern_api.AddSeamlinePairGroup(pa, la, pb, child, 0, True, same):
            raise RuntimeError("Could not sew " + NAMES[pa] + " to its line in " + NAMES[pb])
        inner.append([NAMES[pa], round(pattern_api.GetLineLength(pa, la), 1), round(pattern_api.GetLineLength(pb, child, 0), 1)])
    report["inner_seams_mm"] = inner
    report["seam_groups"] = pattern_api.GetSeamlinePairGroupCount() - groups0
    if report["seam_groups"] != len(PAIRS) + len(TACKS) + len(INNER):
        raise RuntimeError("Unexpected count of MD sewing groups: " + str(report["seam_groups"]))
    # find the added fabric by name (run-g: with the waistcoat's brocade in the scene the new fabric did not land at the
    # old count's index, and the cravat was given the brocade)
    before = [fabric_api.GetFabricName(i) for i in range(fabric_api.GetFabricCount(False))]
    fabric_api.AddFabric(FABRIC)
    after = [fabric_api.GetFabricName(i) for i in range(fabric_api.GetFabricCount(False))]
    if len(after) != len(before) + 1:
        raise RuntimeError("Could not add the fabric preset: " + FABRIC)
    stem = FABRIC.replace("\\\\", "/").split("/")[-1].rsplit(".", 1)[0]
    new = [i for i, n in enumerate(after) if n not in before or after.count(n) > before.count(n)]
    cand = [i for i in new if stem.lower().replace(" ", "") in after[i].lower().replace(" ", "")] or new
    if len(cand) != 1:
        raise RuntimeError("Could not find the added fabric: " + repr((before, after)))
    fi = cand[0]
    report["fabric"] = fabric_api.GetFabricName(fi)
    report["fabrics_in_scene"] = after
    if abs(float(utility_api.GetAvatarProperties(0)["SkinOffsetMM"]) - SKIN) > 0.01:
        utility_api.SetAvatarProperties(0, {"SkinOffsetMM": str(SKIN)})
    report["skin_offset_mm"] = float(utility_api.GetAvatarProperties(0)["SkinOffsetMM"])
    for p, name in enumerate(NAMES):
        fabric_api.AssignFabricToPattern(fi, p, 1)
        pattern_api.SetParticleDistanceOfPattern(p, PD[name])
        pattern_api.SetWidthShrinkagePercentage(p, SHRINK[p] * DRAW.get(name, [[0, 1.0]])[0][1])
        pattern_api.SetHeightShrinkagePercentage(p, SHRINK[p])
        pattern_api.SetPatternLayer(p, LAYER[name])
        pattern_api.SetAddlThicknessCollision(p, COLLISION)
        pattern_api.SetPatternPieceGrainDirection(p, GRAIN[name])
        pattern_api.SetPatternStrengthen(p, STRENGTHEN[name])
    for p in FREEZE:                                      # run-i: the stays on the collar's base hold where placed
        pattern_api.SetPatternFreeze(p, True)
    report["frozen_stays"] = [NAMES[p] for p in FREEZE]
    # elastics: (pattern, line, share of the line's length at the cloth's simulated size); a scratch probe on
    # 2026-12-09 drew a free 120 mm edge to 60 mm in 60 frames
    report["elastic"] = []
    for p, line, ratio in ELASTIC:
        L = pattern_api.GetLineLength(p, line)
        total = L * SHRINK[p] / 100.0 * ratio
        pattern_api.SetPatternPieceElastic(p, line, True)
        pattern_api.SetPatternPieceElasticTotalLength(p, line, total)
        report["elastic"].append([p, line, round(L, 1), round(total, 1)])
    report["fabric_by_pattern"] = [fabric_api.GetFabricName(fabric_api.GetFabricIndexForPattern(p)) for p in range(pattern_api.GetPatternCount())]
    if any(n != report["fabric"] for n in report["fabric_by_pattern"][:len(NAMES)]):
        raise RuntimeError("The cravat is not on its fabric: " + repr(report["fabric_by_pattern"]))
    report["grain_deg"] = [pattern_api.GetPatternPieceGrainDirection(p) for p in range(len(NAMES))]
    report["collision_mm"] = [pattern_api.GetAddlThicknessCollisionValue(p) for p in range(len(NAMES))]
    utility_api.SetSimulationLayerBasedCollisionDetection(True)
    utility_api.SetSimulationQuality(0, 0)
    report["solver"] = list(utility_api.GetSimulationQuality())

    def read_v(path):
        out = []
        with open(path) as f:
            for line in f:
                if line.startswith("v "):
                    a = line.split()
                    out.append((float(a[1]), float(a[2]), float(a[3])))
        return out

    def moved(f0, f1):
        A, B = read_v(DRAPE + str(f0) + ".obj"), read_v(DRAPE + str(f1) + ".obj")
        if len(A) != len(B):
            return None
        return max(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2) ** 0.5 for a, b in zip(A, B))

    export_frame("start")
    done = 0
    frames = []
    while True:
        frame = STEPS[len(frames)] if len(frames) < len(STEPS) else done + 300
        t = time.time()
        ok = utility_api.Simulate(frame - done)
        export_frame(frame)
        row = dict(ok=bool(ok), seconds=round(time.time() - t, 1))
        if not ok:
            report["frame_" + str(frame)] = row
            raise RuntimeError("MD reported a simulation error at frame " + str(frame))
        if not done:
            for p in range(len(NAMES)):
                pattern_api.SetPatternLayer(p, 0)
        # draw a piece in by stages (the wrap round the crossing): its width shrinkage after the frames named
        for name, stages in DRAW.items():
            p = NAMES.index(name)
            for f_after, k in stages:
                if f_after == frame:
                    pattern_api.SetWidthShrinkagePercentage(p, SHRINK[p] * k)
                    row.setdefault("drawn", {})[name] = round(pattern_api.GetWidthShrinkagePercentage(p), 2) if hasattr(pattern_api, "GetWidthShrinkagePercentage") else SHRINK[p] * k
        if frame - 300 in frames:
            row["max_move_mm_over_300"] = round(moved(frame - 300, frame), 4)
        report["frame_" + str(frame)] = row
        frames.append(frame)
        done = frame
        last_draw = max([f for st in DRAW.values() for f, _ in st] + [0])
        if frame >= STEPS[-1] and frame - 300 > last_draw and row.get("max_move_mm_over_300", 99) < SETTLE_MM:
            break
        if frame >= MAX_FRAMES:
            break
    report["frames"] = frames
    report["settled"] = row.get("max_move_mm_over_300", 99) < SETTLE_MM
    save_project(FINAL_PROJECT)
    load_project(FINAL_PROJECT)
except Exception as error:
    report["problem"] = str(error)
    save_project(REVIEW_PROJECT)
    load_project(REVIEW_PROJECT)
result = report
"""


def trial_dir(o):
    tag = o.get("tag", "a")
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", tag):
        raise SystemExit("Use letters, numbers, dashes or underscores in the trial tag.")
    return tag, D / f"run-{tag}"


def board_transform(outline, placed, fit):
    """Map draft (board) coordinates onto MD's actual 2D board after the trace moved or scaled the piece (from
    tools/harlequin_m_md_waistcoat.py)."""
    import mdsew
    ring, arclength, _ = mdsew.edge_params(outline)
    starts = [s0 for _, _, s0, _ in fit["lines"]]
    in_draft = np.column_stack([np.interp(starts, arclength, axis) for axis in ring.T])
    in_md = np.asarray(placed["pts"])
    do, mo = in_draft.mean(0), in_md.mean(0)
    u, _, vt = np.linalg.svd((in_draft - do).T @ (in_md - mo))
    transform = (u @ vt) / fit["scale"][0]
    offset = mo - do @ transform
    residual = np.linalg.norm(in_draft @ transform + offset - in_md, axis=1)
    if not np.isfinite(residual).all() or residual.max() > 8:
        raise ValueError(f"The traced piece moved its draft marks by up to {residual.max():.1f} mm")
    return transform, offset


def check_frame(path):
    import mdsew
    v, uv, groups = mdsew.read_drape(path)
    pieces = {name: faces for name, faces in groups.items() if faces and name in PIECES}   # (the frozen waistcoat too)
    if set(pieces) != set(PIECES) or not (np.isfinite(v).all() and np.isfinite(uv).all()):
        raise SystemExit(f"Unexpected pieces or coordinates in {path.name}: {list(pieces)}")
    return {name: len(faces) for name, faces in pieces.items()}


def write_collider(run):
    """MD's collision avatar: avatar.npz without the collar's inner faces. The collar is a thin closed shell; a cloth
    point pressed a millimetre into it lies behind both its faces and MD pushed it out through the inner one (run-a:
    399 band triangles through the collar). Its outer face and the neck inside it are what the band rests on."""
    d = np.load(run / "avatar.npz")
    AV, AF, AP, parts = d["V"], d["F"], d["part"], list(d["parts"])
    cy = json.loads((run / "body.json").read_text())["neck_centre_y"]
    T = AV[AF]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    rad = T.mean(1) - [0.0, cy, 0.0]
    rad[:, 2] = 0
    rad /= np.maximum(np.linalg.norm(rad, axis=1, keepdims=True), 1e-12)
    facing_in = (n * rad).sum(1) < -0.3
    # run-g on: no waistcoat or buttons in the avatar at all: the waistcoat is frozen cloth in MD (runs e-f kept its
    # inner faces and MD pushed the blades between it and the shirt out through its outer face)
    inner = (AP == parts.index("collar")) & facing_in
    drop = inner | np.isin(AP, [parts.index("waistcoat"), parts.index("buttons")])
    F = AF[~drop]
    # run-h: the knot pad (a hidden form inside the knot) joins the collider, and the run's avatar.npz as its own part
    pad_faces = 0
    if (run / "pad.npz").is_file():
        pd_ = np.load(run / "pad.npz")
        n0 = len(AV)
        AV = np.vstack([AV, pd_["V"]])
        F = np.vstack([F, pd_["F"] + n0])
        pad_faces = len(pd_["F"])
        if "knot_pad" not in parts:
            np.savez(run / "avatar.npz", V=AV, F=np.vstack([AF, pd_["F"] + n0]),
                     part=np.concatenate([AP, np.full(len(pd_["F"]), len(parts))]), parts=np.array(parts + ["knot_pad"]))
    lines = ["o avatar", "g avatar"] + [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in AV]
    lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path = run / "avatar-md.obj"
    path.write_text("\n".join(lines) + "\n")
    (run / "collider.json").write_text(json.dumps(dict(
        collar_inner_faces_dropped=int((inner & (AP[:len(inner)] == parts.index("collar"))).sum()),
        collar_faces=int((AP == parts.index("collar")).sum()),
        waistcoat_and_buttons_faces_dropped=int(np.isin(AP, [parts.index("waistcoat"), parts.index("buttons")]).sum()),
        knot_pad_faces=pad_faces)))
    return path


def place(o):
    import mdsew
    tag, run = trial_dir(o)
    dry = o.get("dry") == "1"
    steps = [int(n) for n in o.get("steps", "100,300,600,900,1200,1500,1800,2100").split(",")]
    max_frames = int(o.get("max_frames", "4500"))
    pd = float(o.get("pd", "7"))
    PD = dict(tie=pd, wrap=float(o.get("pd_wrap", "5")))
    collision = float(o.get("collision", "0.5"))
    skin = float(o.get("skin", "1"))
    fabric = FABRIC_DIR / (o.get("fabric", SILK) + ".zfab")
    # run-i: the frozen stays on the collar's base, when the draft made them
    stays = [n for n in STAYS if (D / f"{n}.obj").is_file() and n in json.loads((D / "outlines.json").read_text())]
    order = list(PIECES) + stays
    PD.update({n: 5.0 for n in stays})
    inputs = ["avatar.obj", "avatar.npz", "body.json", "outlines.json", "seams.json", "pattern.json", "placed.npz",
              "measurements.json", "sheet.json", *(f"{n}.obj" for n in order)]
    missing = [str(p) for p in [*(D / n for n in inputs), fabric, MD_EMPTY] if not p.is_file()]
    if missing:
        raise SystemExit("Missing trial inputs: " + ", ".join(missing))
    if run.exists():
        raise SystemExit(f"Trial {tag} already exists. Use a new tag to keep it.")
    run.mkdir()
    if o.get("pad", "1") == "1" and (D / "pad.npz").is_file():
        inputs.append("pad.npz")                                   # run-h: the knot pad
    for n in inputs:
        shutil.copy2(D / n, run / n)
    outlines = json.loads((run / "outlines.json").read_text())
    spec = json.loads((run / "seams.json").read_text())
    clean = run / "cravat-empty.zprj"
    shutil.copy2(MD_EMPTY, clean)
    placement = run / "cravat-placement.zprj"
    collider = write_collider(run)
    # the approved waistcoat, copied in (its own files are not touched)
    wc_zprj, wc_names = None, []
    if o.get("waistcoat", "1") == "1":
        wc_zprj = run / "waistcoat-approved.zprj"
        shutil.copy2(WAISTCOAT_ZPRJ, wc_zprj)
        shutil.copy2(WAISTCOAT_DRAPE, run / "waistcoat-approved-drape-600.obj")
        wc_names = ["front_l", "front_r", "back_r", "back_l"]
    wc_layer, wc_coll = int(o.get("wc_layer", "1")), float(o.get("wc_collision", "1.0"))
    shared = mdsew.md_vars(PLACED_PROJECT=placement.as_posix(), REVIEW_PROJECT=(run / "cravat-recovery.zprj").as_posix(),
                          NAMES=order, WC_NAMES=wc_names, WC_LAYER=wc_layer, WC_COLLISION=wc_coll)
    args = mdsew.md_vars(CLEAN=clean.as_posix(), AVATAR=collider.as_posix(),
                        OBJS=[(run / f"{n}.obj").as_posix() for n in order], ORDER=order, MIRRORS=[],
                        WAISTCOAT=wc_zprj.as_posix() if wc_zprj else "", WAISTCOAT_PIECES=len(wc_names))
    body = mdsew.PLACE.replace("    import_api.ImportOBJ(path, o)",
                               "    before = pattern_api.GetPatternCount()\n"
                               "    import_api.ImportOBJ(path, o)\n"
                               "    if pattern_api.GetPatternCount() != before + 1:\n"
                               "        log['problem'] = 'MD could not trace the flat outline of ' + path\n"
                               "        break")
    reply = md_call(shared + args + MD_PROJECT + "check_scene()\n" + body + MD_FINISH_PLACEMENT, 300)
    (run / "placement.json").write_text(json.dumps(reply, indent=2), encoding="utf-8")
    log = reply.get("result") or {}
    if reply.get("error") or log.get("problem") or reply.get("dialogs"):
        raise SystemExit(f"MD placement needs attention. See {run / 'placement.json'}")
    placed = log["pieces"]
    pairs, fit, seams = mdsew.sew_by_position(outlines, placed, order, spec["seams"], by="arc", slack=10.0,
                                             prefer={n: mdsew.uv_winding(run / f"{n}.obj") for n in order})
    print("\n".join(seams), flush=True)
    shrink = mdsew.shrinkage(fit, order)
    tacks = []
    for t in spec["tacks"]:
        ends = []
        for name, pts in ((t["a"], t["a_pts"]), (t["b"], t["b_pts"])):
            tr, off = board_transform(outlines[name], placed[order.index(name)], fit[name])
            mark = np.asarray(pts) @ tr + off
            # one MD line: the ends corner points, any between them spline points (run-i's tacks run along a curve)
            ends.append((order.index(name), [(float(x), float(y), 0 if k in (0, len(mark) - 1) else 2)
                                             for k, (x, y) in enumerate(mark)]))
        tacks.append(ends)
    # the blades' tops onto curved stitching lines inside the knot (one MD line each: spline points between the ends)
    inner, inner_rep = [], []
    for s in spec.get("inner", []):
        runs, _ = mdsew.seam_runs(fit[s["a"]]["lines"], fit[s["a"]]["total"], mdsew.edge_params(outlines[s["a"]])[2],
                                  s["a1"], s["a2"], 10.0)
        runs = [r for r in runs if r[1] > 10]
        if len(runs) != 1:
            raise SystemExit(f"Expected one traced line along {s['label']}, found {runs}")
        i, n, t0, t1 = runs[0]
        tr, off = board_transform(outlines[s["b"]], placed[order.index(s["b"])], fit[s["b"]])
        mark = np.asarray(s["b_pts"]) @ tr + off
        pts = [(float(x), float(y), 0 if k in (0, len(mark) - 1) else 2) for k, (x, y) in enumerate(mark)]
        inner.append((order.index(s["a"]), i, order.index(s["b"]), pts, bool(t1 > t0)))
        inner_rep.append(f"{s['label']}: {s['a']} line {i} ({n:.0f} mm, runs {'with' if t1 > t0 else 'against'} the line) "
                     f"gathered onto a {s['b_len_mm']:.0f} mm line in {s['b']}")
    print("\n".join(inner_rep), flush=True)
    # run-h: elastics on the wrap's top and bottom edges (each traced line along the edge, drawn to the drafted share)
    elastic, elastic_rep = [], []
    for e in spec.get("elastic", []):
        runs, L = mdsew.seam_runs(fit[e["piece"]]["lines"], fit[e["piece"]]["total"],
                                  mdsew.edge_params(outlines[e["piece"]])[2], e["c1"], e["c2"], 10.0)
        runs = [r for r in runs if r[1] > 3]
        cover = sum(r[1] for r in runs) / L
        if cover < 0.9:
            raise SystemExit(f"The traced lines cover {100 * cover:.0f}% of {e['label']}: {runs}")
        for i, n, t0, t1 in runs:
            elastic.append((order.index(e["piece"]), i, float(e["ratio"])))
        elastic_rep.append(f"{e['label']}: lines {[r[0] for r in runs]} ({100 * cover:.0f}% of {L:.0f} mm) on an elastic"
                           f" drawn to {100 * e['ratio']:.0f}%")
    print("\n".join(elastic_rep), flush=True)
    trial = dict(seams=seams, pairs=pairs, inner=inner, inner_seams=inner_rep, elastic=elastic, elastic_plan=elastic_rep, shrinkage_pct=dict(zip(order, shrink)), tacks=tacks,
                 corner_error_mm={n: fit[n]["worst"] for n in order}, particle_distance_mm=PD, collision_mm=collision,
                 skin_offset_mm=skin, fabric=fabric.stem, frames=steps,
                 md_lines={n: len(placed[i]["lens"]) for i, n in enumerate(order)})
    (run / "trial.json").write_text(json.dumps(trial, indent=2), encoding="utf-8")
    # the tracer leaves 2-5 mm lines either side of a notch unsewn: on a seam under 60 mm that is up to a fifth of it
    def low(s):
        cover = min(map(int, re.findall(r"(\d+)%", s)))
        short = max(map(float, re.findall(r"\((\d+) mm\)", s))) < 60
        return cover < (80 if short else MIN_SEAM_COVER)
    if any(low(s) for s in seams):
        raise SystemExit(f"Some seams cover less than {MIN_SEAM_COVER}% of their edge. See {run / 'trial.json'}")
    if dry:
        print("placed and planned in", run)
        return
    # one layer: the wrap is both behind and in front of the tie, which layers cannot say; his right blade lies over his
    # left by placement
    layer = dict(tie=0, wrap=0, **{n: 0 for n in stays})
    grain = dict(tie=float(o.get("tie_grain", 0)), wrap=0.0, **{n: 0.0 for n in stays})   # straight grain along the tie and round the wrap
    strengthen = dict(tie=False, wrap=False, **{n: False for n in stays})   # no interfacing (the user, 2026-12-09)
    trial["stays_frozen"] = stays
    # the wrap drawn tight round the crossed ends by stages (its width shrinkage, after the frames named)
    draw_k = float(o.get("wrap_draw", "0.68"))
    draw = {"wrap": [[0, 1.0], [100, 1 - (1 - draw_k) / 2], [300, draw_k]]} if draw_k < 1 else {}
    trial["wrap_draw"] = draw
    trial["waistcoat"] = dict(zprj=str(wc_zprj) if wc_zprj else None, layer=wc_layer, collision_mm=wc_coll, patterns=wc_names,
                              placement_log=dict(imported=log.get("waistcoat_import"), patterns=log.get("waistcoat_patterns")))
    args = mdsew.md_vars(PAIRS=pairs, TACKS=tacks, INNER=inner, SHRINK=shrink, PD=PD, SKIN=skin, COLLISION=collision, LAYER=layer,
                        GRAIN=grain, STRENGTHEN=strengthen, ELASTIC=elastic, FABRIC=fabric.as_posix(), STEPS=steps, DRAW=draw,
                        MAX_FRAMES=max_frames, SETTLE_MM=0.1, DRAPE=(run / "drape-").as_posix(),
                        FREEZE=[order.index(n) for n in stays],
                        FINAL_PROJECT=(run / f"cravat-md-{tag}.zprj").as_posix())
    reply = md_call(shared + args + MD_DRAPE, 3600)
    trial["simulation"] = reply
    trial["layers"], trial["grain_deg"], trial["strengthen"] = layer, grain, strengthen
    res = reply.get("result") or {}
    if res.get("frames"):
        trial["frames"] = res["frames"]
    (run / "trial.json").write_text(json.dumps(trial, indent=2), encoding="utf-8")
    if reply.get("error") or res.get("problem") or reply.get("dialogs"):
        raise SystemExit(f"MD sewing or simulation needs attention. See {run / 'trial.json'}")
    trial["triangles"] = {str(f): check_frame(run / f"drape-{f}.obj") for f in ["start", *trial["frames"]]}
    (run / "trial.json").write_text(json.dumps(trial, indent=2), encoding="utf-8")
    print("MD project and frames saved in", run, json.dumps(trial["triangles"][str(trial["frames"][-1])]),
          json.dumps({k: v for k, v in res.items() if k != "inner_seams_mm"}))


# ====================================================================================================== measure (Blender)
def load_drape(path, everything=False):
    """A thin MD drape OBJ as {piece: (V metres z-up, F triangles)} with each piece's own vertices: the cravat's pieces
    (everything: the frozen waistcoat's too)."""
    import mdsew
    V, _, objs = mdsew.read_drape(path)
    out = {}
    for name, F in objs.items():
        if not F or (name not in PIECES and not everything):
            continue
        F = np.array([[v for v, _ in f] for f in F])
        idx = np.unique(F)
        remap = {int(i): k for k, i in enumerate(idx)}
        out[name] = (V[idx] / 1000.0, np.vectorize(remap.get)(F))
    return out


def split_tie(run, dr):
    """The tie's band and two blades, as separate (V, F) pieces: each drape vertex takes the region of the drafted
    point nearest its place in the start frame (MD keeps the vertex order between frames; its own mesh is not the
    draft's grid). Regions: 0 band, 1 his right blade (the end from his left, over), -1 his left blade."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    p = np.load(run / "placed.npz")
    P, T, Rg = p["tie_p"], p["tie_t"], p["tie_region"]
    tp = BVHTree.FromPolygons([tuple(v) for v in P], [tuple(int(i) for i in f) for f in T], all_triangles=True)
    V0 = load_drape(run / "drape-start.obj")["tie"][0]
    V, F = dr["tie"]
    lab = np.zeros(len(V0), int)
    for i, v in enumerate(V0):
        hit = tp.find_nearest(Vector(v))
        tri = T[hit[2]]
        k = tri[int(np.argmin(np.linalg.norm(P[tri] - v, axis=1)))]
        lab[i] = Rg[k]
    out = {}
    for r, name in ((0, "band"), (1, "blade_r"), (-1, "blade_l")):
        fm = np.sum(lab[F] == r, axis=1) >= 2
        idx = np.unique(F[fm])
        remap = np.full(len(V), -1)
        remap[idx] = np.arange(len(idx))
        out[name] = (V[idx], remap[F[fm]])
    return out, lab


def boundary_edges(F):
    cnt = {}
    for f in F:
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    return [k for k, c in cnt.items() if c == 1]


def band_cover(cV, body, AV, AF, AP, parts):
    """The band over the collar, by azimuth (body.json's collar sections, every 5 degrees): the lowest and highest cloth
    (cV: every cravat point) within 2.5 degrees and 30 mm of the collar's outer base, against where the collar shows from
    (its base, or the waistcoat's edge where that is higher) and its top. below_mm < 0: collar shows under the cloth.
    Returns (rows, worst, named). Used by measure_in_blender and tools/import_harlequin_m_md_cravat.py."""
    cy = body["neck_centre_y"]
    acv = np.degrees(np.arctan2(cV[:, 0], cV[:, 1] - cy))
    rows = []
    wc = AP == parts.index("waistcoat")
    Cw = AV[AF[wc]].mean(1)
    aw = np.degrees(np.arctan2(Cw[:, 0], Cw[:, 1] - cy))
    rw = np.hypot(Cw[:, 0], Cw[:, 1] - cy)
    for c in body["collar"]:
        if "z_base" not in c:
            continue
        a = ((c["a"] + 180) % 360) - 180
        m = (np.abs((acv - a + 180) % 360 - 180) < 2.5) & (np.hypot(cV[:, 0], cV[:, 1] - cy) < c["r_out_base_mm"] / 1000 + 0.03)
        mw = (np.abs((aw - a + 180) % 360 - 180) < 2.5) & (rw < c["r_out_base_mm"] / 1000 + 0.02) & (Cw[:, 2] < c["z_top"])
        z_wc = float(Cw[mw, 2].max()) if mw.any() else None
        vis_lo = max(c["z_base"], z_wc or 0)                  # the collar shows from here (the waistcoat hides below)
        if not m.any():
            rows.append(dict(a=int(a), below_mm=-99.0, above_mm=-99.0, note="no cloth"))
            continue
        lo, hi = float(cV[m, 2].min()), float(cV[m, 2].max())
        rows.append(dict(a=int(a), band_lo=round(lo, 4), band_hi=round(hi, 4), collar_base=c["z_base"], collar_top=c["z_top"],
                         waistcoat_edge=round(z_wc, 4) if z_wc else None,
                         below_mm=round(1000 * (vis_lo - lo), 1), above_mm=round(1000 * (hi - c["z_top"]), 1)))
    worst = dict(below_mm=min(r["below_mm"] for r in rows), above_mm=min(r["above_mm"] for r in rows),
                 at_below=min(rows, key=lambda r: r["below_mm"])["a"], at_above=min(rows, key=lambda r: r["above_mm"])["a"])
    named = {k: min(rows, key=lambda r: abs(((r["a"] - a) + 180) % 360 - 180))
             for k, a in (("front_right_-30", -30), ("front_left_30", 30), ("right_-90", -90), ("left_90", 90), ("back_180", 180))}
    return rows, worst, named


def band_gap_to_collar(bV, body, Tcol):
    """Each band point's distance (mm) to the collar (BVH Tcol), for points away from the knot (|azimuth| >= 30) and
    within the collar's height at their azimuth."""
    from mathutils import Vector
    cy = body["neck_centre_y"]
    abv = np.degrees(np.arctan2(bV[:, 0], bV[:, 1] - cy))
    gaps = []
    for i, p in enumerate(bV):
        a = abv[i]
        if abs(a) < 30:
            continue
        c = min((c for c in body["collar"] if "z_base" in c), key=lambda c: abs(((c["a"] - a) + 180) % 360 - 180))
        if c["z_base"] <= p[2] <= c["z_top"]:
            gaps.append(Tcol.find_nearest(Vector(p))[3])
    gaps = np.array(gaps) * 1000
    return dict(n=len(gaps), median=round(float(np.median(gaps)), 2), p95=round(float(np.percentile(gaps, 95)), 2),
                max=round(float(gaps.max()), 2), share_over_4=round(float(np.mean(gaps > 4)), 4))


PAD_VIEWS = ((0, 1, 0), (0.707, 0.707, 0), (-0.707, 0.707, 0), (0, 0.819, -0.574))   # front, his left 45, his right 45, below


def pad_cover(pv, trees, views=PAD_VIEWS):
    """Share of the pad's points facing each view (front, his left 45, his right 45, from below: the close-knot-below
    camera, 35 degrees under) whose ray toward the viewer meets any of the cloth BVHs in trees."""
    from mathutils import Vector
    cov = []
    for dvec in views:
        dv = Vector(dvec)
        front = [p for p in pv if (p - pv.mean(0)) @ np.array(dvec) > 0]
        hit = [any(t.ray_cast(Vector(p) + dv * 0.0002, dv, 0.2)[0] is not None for t in trees) for p in front]
        cov.append(round(float(np.mean(hit)), 3))
    return cov


def jaw_clearance(meshes, every=2):
    """Straight up from every `every`-th cloth point to each of the 32 male heads (the nearest head above), and the
    heads the cloth crosses (meshes: {name: (V, F)})."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    def tree(V, F):
        return BVHTree.FromPolygons([tuple(p) for p in V], [tuple(int(i) for i in f) for f in F], all_triangles=True)
    src = (ROOT / "tools/measure_y2k_heads.py").read_text(encoding="utf-8")
    ns = {"__file__": str(ROOT / "tools/measure_y2k_heads.py")}
    exec(src[:src.index("def tree(")], ns)
    allV = np.vstack([V for V, _ in meshes.values()])
    best, head_cross = None, {}
    for f in sorted(HEADS.glob("*_M_NKD_Head_*.gltf")):
        M = ns["load"](f)
        P, I = M["Mesh"] if "Mesh" in M else M[""]
        th = BVHTree.FromPolygons([tuple(p) for p in P], [tuple(int(i) for i in t) for t in I], all_triangles=True)
        for p in allV[::every]:
            h = th.ray_cast(Vector(p), Vector((0, 0, 1)), 0.3)
            if h[0] is not None and (best is None or h[3] < best[0]):
                best = (h[3], f.stem, p)
        n = 0
        for nm, (V, F) in meshes.items():
            n += len(tree(V, F).overlap(th))
        if n:
            head_cross[f.stem] = n
    return dict(min_clearance_up_mm=round(1000 * best[0], 1), head=best[1], at=[round(float(c), 4) for c in best[2]],
                heads_crossed=head_cross)


def measure_in_blender(run, frame, prev):
    import bpy  # noqa: F401
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    import meshlib as ml
    import mdsew

    d = np.load(run / "avatar.npz")
    AV, AF, AP, parts = d["V"], d["F"], d["part"], list(d["parts"])
    body = json.loads((run / "body.json").read_text())
    cy = body["neck_centre_y"]
    trial = json.loads((run / "trial.json").read_text())
    dr = load_drape(run / f"drape-{frame}.obj")
    dp = load_drape(run / f"drape-{prev}.obj")
    R = dict(frame=frame, compared_with=prev)

    def tree(V, F):
        return BVHTree.FromPolygons([tuple(p) for p in V], [tuple(int(i) for i in f) for f in F], all_triangles=True)

    def az(P):
        return np.degrees(np.arctan2(P[:, 0], P[:, 1] - cy))

    # 0. the frozen waistcoat in MD against the approved drape it came from, and against the workbench shell
    wd = run / "waistcoat-approved-drape-600.obj"
    R["frozen_waistcoat"] = None
    if wd.is_file():
        allf = load_drape(run / f"drape-{frame}.obj", everything=True)
        mdw = {n: v for n, v in allf.items() if n not in PIECES}
        ap = load_drape(wd, everything=True)
        if mdw:
            dists = []
            for n, (V, F) in mdw.items():
                if n in ap:
                    Va, Fa = ap[n]
                    ta = tree(Va, Fa)
                    dists += [ta.find_nearest(Vector(p))[3] for p in V[::5]]
            dists = np.array(dists) * 1000
            R["frozen_waistcoat"] = dict(pieces=sorted(mdw), moved_from_approved_drape_mm=dict(
                median=round(float(np.median(dists)), 3), max=round(float(dists.max()), 3)) if len(dists) else None)
    # 1. sewing and settling
    R["triangles"] = {n: int(len(F)) for n, (V, F) in dr.items()}
    R["triangles_total"] = int(sum(R["triangles"].values()))
    R["settle_max_move_mm"] = {n: round(1000 * float(np.linalg.norm(dr[n][0] - dp[n][0], axis=1).max()), 4) for n in dr}
    R["md_sewing"] = dict(line_pairs=len(trial["pairs"]), tacks=len(trial["tacks"]),
                          groups=trial["simulation"]["result"]["seam_groups"], plan=trial["seams"])
    # sewn in 3D: boundary vertices lying on another piece's boundary (or the same piece's, away from themselves)
    bnd = {n: boundary_edges(F) for n, (V, F) in dr.items()}
    bverts = {n: np.unique(np.array(e)) for n, e in bnd.items()}
    sewn = {}
    for a in dr:
        Va = dr[a][0]
        for b in dr:
            Vb = dr[b][0]
            ib = bverts[b]
            Tb = BVHTree.FromPolygons([tuple(Vb[i]) for i in ib], [], all_triangles=True) if False else None
            on = set()
            for i in bverts[a]:
                dd = np.linalg.norm(Vb[ib] - Va[i], axis=1)
                if a == b:
                    dd[ib == i] = 9
                    # not a neighbour along the piece: at least 20 mm away round the outline
                    dd[np.linalg.norm(Va[ib] - Va[i], axis=1) < 0] = 9
                if dd.min() < 0.0004:
                    on.add(int(i))
            L = sum(np.linalg.norm(Va[p] - Va[q]) for p, q in bnd[a] if p in on and q in on)
            if L > 0.003:
                sewn[f"{a}|{b}"] = round(1000 * float(L), 1)
    R["sewn_3d_mm"] = sewn
    pairs = []
    for k, L in sewn.items():
        a, b = k.split("|")
        if a < b or a == b:
            pairs.append(dict(seam=f"{a}-{b}", a_mm=L, b_mm=sewn.get(f"{b}|{a}", L),
                              diff_mm=round(abs(L - sewn.get(f"{b}|{a}", L)), 2)))
    R["seam_length_pairs"] = pairs

    sp, _ = split_tie(run, dr)
    # 2. the band over the collar (cover from all the cloth; the gap to the collar from the band)
    bV, bF = sp["band"]
    cV = np.vstack([dr["tie"][0], dr["wrap"][0]])
    coll = AP == parts.index("collar")
    Tcol = tree(AV, AF[coll])
    R["band_cover"], R["band_cover_worst"], R["band_cover_named"] = band_cover(cV, body, AV, AF, AP, parts)
    R["band_gap_to_collar_mm"] = band_gap_to_collar(bV, body, Tcol)

    # 3. the knot: the wrap
    kV, kF = dr["wrap"]
    R["knot"] = dict(centre_x_mm=round(1000 * float((kV[:, 0].max() + kV[:, 0].min()) / 2), 2),
                     mean_x_mm=round(1000 * float(kV[:, 0].mean()), 2),
                     width_mm=round(1000 * float(np.ptp(kV[:, 0])), 1), height_mm=round(1000 * float(np.ptp(kV[:, 2])), 1),
                     z_lo_hi=[round(float(kV[:, 2].min()), 4), round(float(kV[:, 2].max()), 4)])
    front = (np.abs(bV[:, 0]) < 0.01)
    yb = float(bV[front, 1].min()) if front.any() else cy
    R["knot"]["depth_mm"] = round(1000 * float(kV[:, 1].max() - kV[:, 1].min()), 1)
    R["knot"]["stands_in_front_of_neck_mm"] = round(1000 * float(kV[:, 1].max() - (cy + ml.NeckField(NECK).rad_at(float(kV[:, 2].mean()), 0))), 1)
    neck = AP == parts.index("neck")
    Tneck = tree(AV, AF[neck])
    R["knot"]["min_gap_to_neck_mm"] = round(1000 * min(Tneck.find_nearest(Vector(p))[3] for p in kV), 2)
    # its back's clearance to the neck: the wrap points behind its middle (y below its mean)
    back = kV[kV[:, 1] < kV[:, 1].mean()]
    R["knot"]["back_min_gap_to_neck_mm"] = round(1000 * min(Tneck.find_nearest(Vector(p))[3] for p in back), 2)
    R["band"] = dict(min_gap_to_neck_mm=round(1000 * min(Tneck.find_nearest(Vector(p))[3] for p in bV), 2))
    # the wrap's edges (two loops once its back seam is sewn): their round now and at the start (the elastics' pinch)
    def loops(V, F):
        E = boundary_edges(F)
        adj = {}
        for a, b in E:
            adj.setdefault(a, []).append(b)
            adj.setdefault(b, []).append(a)
        seen, out = set(), []
        for s in adj:
            if s in seen:
                continue
            comp, st = [], [s]
            while st:
                x = st.pop()
                if x not in seen:
                    seen.add(x)
                    comp.append(x)
                    st += adj[x]
            cs = set(comp)
            out.append((float(V[comp][:, 2].mean()), 1000 * sum(float(np.linalg.norm(V[a] - V[b])) for a, b in E if a in cs and b in cs)))
        return sorted(out)
    w0 = load_drape(run / "drape-start.obj")["wrap"]
    R["knot"]["edge_loops_now_mm"] = [round(L, 1) for _, L in loops(*dr["wrap"])]
    R["knot"]["edge_loops_start_mm"] = [round(L, 1) for _, L in loops(*w0)]
    # its round at the middle (a slice through the wrap at its mean height, the hull of the points within 2 mm)
    zm = float(kV[:, 2].mean())
    sl = kV[np.abs(kV[:, 2] - zm) < 0.002][:, :2]
    if len(sl) > 3:
        H = mdsew.convex_hull_2d(sl * 1000)
        R["knot"]["middle_round_hull_mm"] = round(float(np.sum(np.linalg.norm(H - np.roll(H, -1, 0), axis=1))), 1)
    if "knot_pad" in parts:
        pm = AP == parts.index("knot_pad")
        pv = AV[np.unique(AF[pm])]
        Tw_ = tree(kV, kF)
        Tt_ = tree(*dr["tie"])
        # covered from the front: rays from each pad point toward the viewer (+y, and 45 degrees either side) meet cloth
        cov = pad_cover(pv, (Tw_, Tt_))
        R["pad"] = dict(triangles=int(pm.sum()), centre_x_mm=round(1000 * float((pv[:, 0].max() + pv[:, 0].min()) / 2), 2),
                        size_mm=[round(1000 * float(np.ptp(pv[:, k])), 1) for k in range(3)],
                        covered_from_front_and_45s=cov,
                        wrap_min_gap_mm=round(1000 * min(tree(AV, AF[pm]).find_nearest(Vector(p))[3] for p in kV), 2))

    # 4. blades: visible (nothing of the waistcoat in front, +y) or under the waistcoat
    z_k = float(kV[:, 2].min())
    Twc = tree(AV, AF[np.isin(AP, [parts.index("waistcoat"), parts.index("buttons")])])
    Tshirt = tree(AV, AF[np.isin(AP, [parts.index("shirt"), parts.index("body")])])
    bl = {}
    B_hull = AV[np.unique(AF[np.isin(AP, [parts.index(p) for p in ("body", "shirt", "waistcoat", "buttons")])])] * 1000
    # the fair tape line for the blades in the V: body, shirt and collar (the waistcoat in the hull inflates it)
    B_fair = AV[np.unique(AF[np.isin(AP, [parts.index(p) for p in ("body", "shirt", "collar")])])] * 1000
    for n in ("blade_r", "blade_l"):
        V, F = sp[n]
        hid = np.array([Twc.ray_cast(Vector(p) + Vector((0, 0.0003, 0)), Vector((0, 1, 0)), 0.1)[0] is not None for p in V])
        vis = ~hid & (V[:, 2] < z_k)
        Vv = V[vis]
        hd = mdsew.hull_depth(Vv * 1000, B_hull) if len(Vv) else np.zeros(1)
        hf = mdsew.hull_depth(Vv * 1000, B_fair) if len(Vv) else np.zeros(1)
        k = int(np.argmin(V[:, 2]))
        # where it goes under: hidden points with a visible neighbour
        nb = np.zeros(len(V), bool)
        for f in F:
            if hid[f].any() and (~hid[f]).any():
                nb[f[hid[f]]] = True
        ent = V[nb]
        bl[n] = dict(tip_z_cm=round(100 * float(V[k, 2]), 2), tip_x_mm=round(1000 * float(V[k, 0]), 1), tip_hidden=bool(hid[k]),
                     points=len(V), hidden_points=int(hid.sum()),
                     visible_lowest_z_cm=round(100 * float(Vv[:, 2].min()), 2) if len(Vv) else None,
                     visible_hull_depth_p95_max_mm=[round(float(max(np.percentile(hd, 95), 0)), 2), round(float(max(hd.max(), 0)), 2)],
                     visible_hull_deepest_at=[round(float(c), 4) for c in Vv[int(np.argmax(hd))]] if len(Vv) else None,
                     visible_fair_hull_depth_p95_max_mm=[round(float(max(np.percentile(hf, 95), 0)), 2), round(float(max(hf.max(), 0)), 2)],
                     visible_fair_hull_deepest_at=[round(float(c), 4) for c in Vv[int(np.argmax(hf))]] if len(Vv) else None,
                     enters_under_z_cm=[round(100 * float(ent[:, 2].min()), 2), round(100 * float(ent[:, 2].max()), 2)] if len(ent) else None,
                     enters_under_x_mm=[round(1000 * float(ent[:, 0].min()), 1), round(1000 * float(ent[:, 0].max()), 1)] if len(ent) else None,
                     hidden_min_gap_to_shirt_mm=round(1000 * min(Tshirt.find_nearest(Vector(p))[3] for p in V[hid]), 2) if hid.any() else None,
                     hidden_min_gap_to_waistcoat_mm=round(1000 * min(Twc.find_nearest(Vector(p))[3] for p in V[hid]), 2) if hid.any() else None,
                     hidden_gap_to_waistcoat_inner_face_mm_p5_median=[round(float(np.percentile(g, q)), 2) for q in (5, 50)]
                     if hid.any() and len(g := np.array([Twc.find_nearest(Vector(p))[3] for p in V[hid]]) * 1000) else None,
                     hidden_gap_to_shirt_mm_p5_median=[round(float(np.percentile(g2, q)), 2) for q in (5, 50)]
                     if hid.any() and len(g2 := np.array([Tshirt.find_nearest(Vector(p))[3] for p in V[hid]]) * 1000) else None,
                     visible_widths_mm={})
        for dz in (2, 6, 10):
            z = z_k - dz / 100
            m = (np.abs(V[:, 2] - z) < 0.002) & vis
            bl[n]["visible_widths_mm"][f"{dz}cm"] = round(1000 * float(np.ptp(V[m, 0])), 1) if m.sum() > 1 else 0.0
            bl[n].setdefault("visible_x_range_mm", {})[f"{dz}cm"] = [round(1000 * float(V[m, 0].min()), 1), round(1000 * float(V[m, 0].max()), 1)] if m.sum() > 1 else None
    R["blades"] = bl
    R["knot_lowest_z"] = round(z_k, 4)
    # which lies over which where they lap: rays from each blade forward (+y) into the other
    Tr, Tl = tree(*sp["blade_r"]), tree(*sp["blade_l"])
    lV = sp["blade_l"][0]
    hit = [Tr.ray_cast(Vector(p) + Vector((0, 0.0005, 0)), Vector((0, 1, 0)), 0.05)[0] is not None for p in lV]
    rV = sp["blade_r"][0]
    under = [Tl.ray_cast(Vector(p) + Vector((0, 0.0005, 0)), Vector((0, 1, 0)), 0.05)[0] is not None for p in rV]
    R["lap"] = dict(blade_l_points_under_blade_r=int(sum(hit)), blade_r_points_under_blade_l=int(sum(under)),
                    blade_l_points=len(lV))

    # 5. crossings: the cloth (band, blades, wrap) against every avatar part, and cloth against cloth (pieces, itself)
    cross = {}
    for n, (V, F) in {**sp, "wrap": dr["wrap"]}.items():
        Tc = tree(V, F)
        for pi, part in enumerate(parts):
            m = AP == pi
            pairs = Tc.overlap(tree(AV, AF[m]))
            if pairs:
                where = np.array([V[F[i]].mean(0) for i, _ in pairs])
                cross[f"{n}~{part}"] = dict(pairs=len(pairs), cloth_tris=len({i for i, _ in pairs}),
                                            around=[round(float(c), 4) for c in where.mean(0)])
    names = list(dr)
    for i, a in enumerate(names):
        for b in names[i:]:
            Va, Fa = dr[a]
            Vb, Fb = dr[b]
            pairs = tree(Va, Fa).overlap(tree(Vb, Fb))
            real = []
            for p, q in pairs:
                A3, B3 = Va[Fa[p]], Vb[Fb[q]]
                if a == b and set(Fa[p]) & set(Fb[q]):
                    continue                                     # neighbours in one piece
                if np.min(np.linalg.norm(A3[:, None] - B3[None], axis=2)) < 0.0005:
                    continue                                     # touching at a sewn point
                real.append((p, q))
            if real:
                where = np.array([Va[Fa[p]].mean(0) for p, _ in real])
                cross[f"{a}~{b}"] = dict(pairs=len(real), around=[round(float(c), 4) for c in where.mean(0)])
    R["crossings"] = cross

    # 6. the heads' jaws: straight up from every cravat point to each of the 32 heads
    R["jaw"] = jaw_clearance(dr)
    out = run / f"measure-{frame}.json"
    out.write_text(json.dumps(R, indent=1))
    print("OUT", json.dumps({k: R[k] for k in ("frozen_waistcoat", "triangles", "triangles_total", "settle_max_move_mm", "seam_length_pairs", "band_cover_worst",
                                               "band_gap_to_collar_mm", "knot", "band", "blades", "lap", "crossings", "jaw")}),
          json.dumps(R.get("pad")))


# ====================================================================================================== render (Blender)
COLOURS = dict(body=(0.80, 0.62, 0.52), neck=(0.80, 0.62, 0.52), shirt=(0.10, 0.10, 0.11), collar=(0.16, 0.16, 0.18),
               waistcoat=(0.75, 0.58, 0.22), buttons=(0.55, 0.42, 0.15),
               band=(0.20, 0.45, 0.85), knot=(0.90, 0.35, 0.25), cap=(0.75, 0.30, 0.65), blade_r=(0.30, 0.70, 0.35), blade_l=(0.85, 0.75, 0.25),
               wrap=(0.90, 0.35, 0.25), knot_pad=(0.55, 0.50, 0.70))
BLACK = (0.035, 0.035, 0.04)


def render_in_blender(run, frame, out_dir):
    import bpy
    import math as m
    from mathutils import Vector

    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    d = np.load(run / "avatar.npz")
    AV, AF, AP, parts = d["V"], d["F"], d["part"], list(d["parts"])

    def add(name, V, F, colour):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in V], [], [tuple(int(i) for i in f) for f in F])
        me.update()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        ob.color = (*colour, 1.0)
        return ob
    av = []
    for pi, part in enumerate(parts):
        F = AF[AP == pi]
        if part == "neck":
            F = F[AV[F].mean(1)[:, 2] < 1.715]                 # drop the flat cap
        av.append(add(part, AV, F, COLOURS[part]))
    dr = load_drape(run / f"drape-{frame}.obj")
    parts3, _ = split_tie(run, dr)                         # the tie coloured as band and blades
    parts3["wrap"] = dr["wrap"]
    cloth = {n: add(n, V, F, COLOURS[n]) for n, (V, F) in parts3.items()}
    sc.render.engine = "BLENDER_WORKBENCH"
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "OBJECT"
    sh.show_specular_highlight = True
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_backface_culling = False
    sc.render.resolution_x = sc.render.resolution_y = 1000
    sc.render.film_transparent = False
    sc.world = sc.world or bpy.data.worlds.new("w")
    sh.background_type = "VIEWPORT"
    sh.background_color = (0.93, 0.93, 0.93)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = 0.01, 5.0
    out_dir.mkdir(parents=True, exist_ok=True)

    def shoot(name, cam_az, centre, scale, elev=0.0, show_avatar=True, black=False, hide=()):
        for o in av:
            o.hide_render = (not show_avatar) or o.name in hide
        for n, o in cloth.items():
            o.color = (*(BLACK if black else COLOURS[n]), 1.0)
            o.hide_render = n in hide
        a, e = m.radians(cam_az), m.radians(elev)
        dvec = Vector((m.sin(a) * m.cos(e), m.cos(a) * m.cos(e), m.sin(e)))
        cam.location = Vector(centre) + dvec * 1.5
        cam.rotation_euler = (-dvec).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        sc.render.filepath = str(out_dir / f"{name}.png")
        bpy.ops.render.render(write_still=True)
        print("OUT render", name)
    # the board's turnaround: Front 0, Front Right 45 (his right), Right 90, ... (camera azimuth = minus the board's)
    board = [(0, "front"), (45, "front-right"), (90, "right"), (135, "back-right"), (180, "back"), (225, "back-left"),
             (270, "left"), (315, "front-left")]
    C = (0.0, 0.02, 1.58)
    for deg, nm in board:
        shoot(f"on-{deg:03d}-{nm}", -deg, C, 0.34, black=True)
    for deg, nm in board:
        shoot(f"pieces-{deg:03d}-{nm}", -deg, C, 0.34)
    for deg, nm in ((0, "front"), (90, "right"), (270, "left"), (180, "back"), (45, "front-right")):
        shoot(f"alone-{deg:03d}-{nm}", -deg, C, 0.30, show_avatar=False)
    # framed on the knot (run-g2's were centred behind it): the wrap's middle
    kc = tuple(float(c) for c in dr["wrap"][0].mean(0))
    shoot("close-knot-front", 0, kc, 0.10, black=True)
    shoot("close-knot-front-pieces", 0, kc, 0.10)
    shoot("close-knot-045-black", -45, kc, 0.10, black=True)
    shoot("close-knot-045-pieces", -45, kc, 0.10)
    shoot("close-knot-315-black", 45, kc, 0.10, black=True)
    shoot("close-knot-side-black", -90, kc, 0.10, black=True, hide=("waistcoat", "buttons"))
    shoot("close-knot-side-pieces", -90, kc, 0.10, hide=("waistcoat", "buttons"))
    shoot("close-knot-side-left-pieces", 90, kc, 0.10, hide=("waistcoat", "buttons"))
    shoot("close-knot-above", 0, kc, 0.12, elev=50)
    shoot("close-knot-below", 0, kc, 0.12, elev=-35)
    if "knot_pad" in parts:
        shoot("close-knot-pad-unwrapped", -30, kc, 0.10, hide=("wrap",))       # the wrap off: the pad and the ends
    # the band's wrap round the collar at the sides and back
    shoot("close-wrap-right", -90, (-0.07, -0.01, 1.665), 0.11)
    shoot("close-wrap-left", 90, (0.07, -0.01, 1.665), 0.11)
    shoot("close-wrap-back", 180, (0, -0.07, 1.68), 0.12)
    shoot("close-wrap-back-above", 180, (0, -0.07, 1.68), 0.14, elev=40)
    # where the blades go under the waistcoat, and their hidden parts with the waistcoat off
    shoot("close-blades-entry", 0, (0, 0.1, 1.52), 0.16)
    shoot("close-blades-entry-black", 0, (0, 0.1, 1.52), 0.16, black=True)
    shoot("close-blades-entry-above", 0, (0, 0.1, 1.52), 0.18, elev=40)
    shoot("close-blades-entry-right", -35, (0, 0.1, 1.52), 0.18)
    shoot("close-blades-entry-left", 35, (0, 0.1, 1.52), 0.18)
    shoot("under-waistcoat-front", 0, (0, 0.1, 1.5), 0.26, hide=("waistcoat", "buttons"))
    shoot("under-waistcoat-side", -90, (0, 0.1, 1.5), 0.26, hide=("waistcoat", "buttons"))


def blender(args, blend=None, timeout=1800):
    cmd = [str(BLENDER), "--background"] + ([str(blend)] if blend else []) + ["--python-exit-code", "1", "--python"] + args
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    out = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.startswith(("OUT", "Traceback", "  File", "Error", "PROBLEM"))
           or "Error" in ln]
    print("\n".join(out))
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit(r.returncode)


if __name__ == "__main__":
    if "--" in sys.argv:                                   # inside Blender
        inner = sys.argv[sys.argv.index("--") + 1:]
        if inner and inner[0] == "avatar":
            avatar_in_blender()
        elif inner and inner[0] == "measure":
            measure_in_blender(Path(inner[1]), inner[2], inner[3])
        elif inner and inner[0] == "render":
            render_in_blender(Path(inner[1]), inner[2], Path(inner[3]))
        else:
            raise SystemExit("inside Blender: avatar | measure | render")
    else:
        cmd = sys.argv[1] if len(sys.argv) > 1 else ""
        if cmd == "avatar":
            blender([str(Path(__file__).resolve()), "--", "avatar"], WORKBENCH)
        elif cmd == "pattern":
            blender([str(PATTERN_SCRIPT), "--"] + sys.argv[2:])
            draw_sheet()
        elif cmd == "place":
            place(opts(sys.argv[2:]))
        elif cmd in ("measure", "render"):
            o = opts(sys.argv[2:])
            tag, run = trial_dir(o)
            frames = json.loads((run / "trial.json").read_text())["frames"]
            frame = o.get("frame", str(frames[-1]))
            if cmd == "measure":
                prev = o.get("prev", str(int(frame) - 300))
                blender([str(Path(__file__).resolve()), "--", "measure", str(run), frame, prev])
            else:
                out = Path(o["out"]) if "out" in o else run / "renders"
                blender([str(Path(__file__).resolve()), "--", "render", str(run), frame, str(out)])
        else:
            raise SystemExit(__doc__)
