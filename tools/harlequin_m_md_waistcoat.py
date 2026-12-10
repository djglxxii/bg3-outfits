"""Harlequin Body Type 2 (HUM_M) waistcoat, made in Marvelous Designer (2026-12-08): the avatar, the pieces put on,
sewn and draped, and the drape measured. The pattern is drafted flat from the body's measurements by
tools/harlequin_m_md_waistcoat_pattern.py; nothing here shapes the cloth, and nothing is traced off a surface.

  python tools/harlequin_m_md_waistcoat.py avatar
      (runs Blender on the workbench, read only) the avatar MD drapes on: HUM_M from the hips up in the game's rest
      pose with the shirt as it is before the old waistcoat's section pressed it (the shirt script run in memory up to
      that section; nothing saved), the standing collar, trousers top, waistband, belt and buckle, the heads' neck and a
      closed head. Writes avatar.obj (MD), avatar.npz (the same in metres with a part label per face) and body.json
      (landmarks) under reference/game/harlequin-bt2/md-waistcoat/.
  python tools/harlequin_m_md_waistcoat.py pattern [key=value ...]
      (runs Blender without a file, for its triangulator) drafts the pieces: outlines.json, seams.json, <piece>.obj
      placed round the body, pattern.json and the pattern sheet.
  python tools/harlequin_m_md_waistcoat.py place [tag=a] [dry=1] [pd=8] [steps=100,300,600] [mirror_back=l] [skin=3]
      In a clean MD trial scene, place and sew the four panels, tack the lap at the five button marks, and drape on
      the CPU. Save the source inputs, project and thin OBJ frames in md-waistcoat/run-<tag>. A dry run only places.
  python tools/harlequin_m_md_waistcoat.py measure [tag=a] [frame=600]
      Measure a simulated OBJ against its own starting OBJ and saved trial inputs.

MD (2025.2) must be open with the md-mcp listener on (port 7421). Method: .claude/skills/bg3-outfit-blender/references/
marvelous-designer.md §8 and §9, pattern-drafting.md; the general steps are scripts/mdsew.py.
Numbers marked [mine] are my choices; [brief] come from the piece's brief (pieces.json stations); [measured] from the
meshes.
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
D = ROOT / "reference/game/harlequin-bt2/md-waistcoat"
WORKBENCH = ROOT / "reference/game/workbench/harlequin-m.blend"
BLENDER = ROOT / "tools/bin/blender.cmd"
SHIRT_SCRIPT = ROOT / "tools/create_harlequin_m_shirt.py"
PATTERN_SCRIPT = ROOT / "tools/harlequin_m_md_waistcoat_pattern.py"
MEASURE_SCRIPT = ROOT / "tools/measure_harlequin_m_waistcoat.py"
NECK = ROOT / "reference/game/workbench/build-harlequin-m-cravat/neck.npz"
HIP_CUT = 0.99          # the avatar's lowest face centre (m) [mine]: 12 cm under the waistcoat's points
ARM_CUT = 0.52          # arms and sleeves kept to this |x| (m) [mine]: past the elbow, far from the waistcoat
PARTS = ["body", "shirt", "collar", "trousers", "waistband", "belt", "buckle", "neck"]
PANELS = ["front_l", "front_r", "back_l", "back_r"]
MD_EMPTY = Path("C:/Program Files/Marvelous Designer Enterprise Network Offline/Preset/Project/MD/Untitled_MD.zprj")
FABRIC_DIR = Path("C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric")
BROCADE = "V2_Woven_Jacquard_Brocade_1"
TACK_LENGTH_MM = 4.0
MIN_SEAM_COVER = 93


def opts(argv):
    return dict(a.split("=", 1) for a in argv if "=" in a)


# ====================================================================================================== avatar (Blender)
def avatar_in_blender():
    import bpy

    D.mkdir(parents=True, exist_ok=True)

    def world_mesh(o):
        dg = bpy.context.evaluated_depsgraph_get()
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        V = np.array([oe.matrix_world @ v.co for v in me.vertices])
        F = [list(p.vertices) for p in me.polygons]
        oe.to_mesh_clear()
        return V, F

    def arm_weight(obj):
        keys = ("Shoulder", "Elbow", "Wrist", "Finger")
        gi = {g.index: g.name for g in obj.vertex_groups}
        w = np.zeros(len(obj.data.vertices))
        for v in obj.data.vertices:
            for g in v.groups:
                if any(k in gi[g.group] for k in keys):
                    w[v.index] += g.weight
        return w

    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    bones = {b.name: tuple(rig.matrix_world @ b.head_local) for b in rig.data.bones}
    body = bpy.data.objects["HUM_M_NKD_Body_A_Mesh"]
    got = {}
    for part, name in (("body", body.name), ("collar", "HQM_Collar"), ("trousers", "HQM_Trousers"),
                       ("waistband", "HQM_Waistband"), ("belt", "HQM_Belt"), ("buckle", "HQM_Buckle")):
        o = bpy.data.objects[name]
        V, F = world_mesh(o)
        got[part] = (V, F, arm_weight(o) if part == "body" else np.zeros(len(V)))
    saved = world_mesh(bpy.data.objects["HQM_Shirt"])

    # the shirt before the old waistcoat's section: that section presses 331 shirt vertices under the old waistcoat's
    # inner face and steps the shirt at its armholes (up to 7.3 mm, 54 vertices over 2 mm [measured, below]); the new
    # waistcoat is draped on the shirt as it is without one. The shirt script is run in memory up to its waistcoat
    # section (as tools/measure_harlequin_m_neck.py runs part of another script); nothing is saved.
    src = SHIRT_SCRIPT.read_text(encoding="utf-8")
    marker = "# ---- the waistcoat -"
    assert marker in src, "the shirt script's waistcoat section has moved: " + marker
    argv, sys.argv = sys.argv, sys.argv[:sys.argv.index("--") + 1]
    ns = {"__file__": str(SHIRT_SCRIPT), "__name__": "shirt_before_waistcoat"}
    exec(compile(src[:src.index(marker)], str(SHIRT_SCRIPT), "exec"), ns)
    sys.argv = argv
    sh = bpy.data.objects["HQM_Shirt"]
    V, F = world_mesh(sh)
    got["shirt"] = (V, F, arm_weight(sh))
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(f) for f in F])
    dd = np.array([tree.find_nearest(tuple(p))[3] for p in saved[0]]) * 1000
    pressed = dict(vertices_over_0_5_mm=int((dd > .5).sum()), over_2_mm=int((dd > 2).sum()), max_mm=round(float(dd.max()), 2),
                   p99_mm=round(float(np.percentile(dd, 99)), 2))

    # the neck and a closed head: the largest of the 32 heads' necks over the body's top edge (the cravat's field), an
    # ellipsoid on it [mine, as tools/hello_owlie_md_jacket_prep_m.py]
    import meshlib as ml
    NF = ml.NeckField(NECK)
    zs = [float(z) for z in NF.Z if 1.56 <= z <= 1.70]
    nn = 72
    ring = np.array([[NF.rad_at(z, 360 * k / nn) * math.sin(2 * math.pi * k / nn),
                      NF.cy_at(z) + NF.rad_at(z, 360 * k / nn) * math.cos(2 * math.pi * k / nn), z]
                     for z in zs for k in range(nn)])
    NV, NFc = [tuple(p) for p in ring], []
    for i in range(len(zs) - 1):
        for k in range(nn):
            a, b = i * nn + k, i * nn + (k + 1) % nn
            NFc.append([a, b, b + nn, a + nn])
    top = ring[-nn:]
    hc = np.array([0.0, top[:, 1].mean() + 0.013, zs[-1] + 0.092])
    rx, ry, rz, nu, nv = .081, .103, .119, 36, 18
    hb = len(NV)
    for j in range(1, nv):
        t = math.pi * j / nv
        for k in range(nu):
            a = 2 * math.pi * k / nu
            NV.append((hc[0] + rx * math.sin(t) * math.sin(a), hc[1] + ry * math.sin(t) * math.cos(a), hc[2] + rz * math.cos(t)))
    tp, bt = len(NV), len(NV) + 1
    NV += [(hc[0], hc[1], hc[2] + rz), (hc[0], hc[1], hc[2] - rz)]
    for j in range(nv - 2):
        for k in range(nu):
            a, b = hb + j * nu + k, hb + j * nu + (k + 1) % nu
            NFc.append([a, a + nu, b + nu, b])
    for k in range(nu):
        NFc.append([tp, hb + k, hb + (k + 1) % nu])
        NFc.append([bt, hb + (nv - 2) * nu + (k + 1) % nu, hb + (nv - 2) * nu + k])
    got["neck"] = (np.array(NV), NFc, np.zeros(len(NV)))

    AV, AF, part_of, arm_of = [], [], [], []
    for part in PARTS:
        V, F, aw = got[part]
        idx = {}
        for f in F:
            c = V[f].mean(0)
            if c[2] < HIP_CUT or abs(c[0]) > ARM_CUT:
                continue
            g = [idx.setdefault(i, len(AV) + len(idx)) for i in f]
            for k in range(1, len(g) - 1):                      # triangles: the measures read them
                AF.append([g[0], g[k], g[k + 1]])
                part_of.append(PARTS.index(part))
                arm_of.append(bool(max(aw[i] for i in f) >= 0.5))
        inv = sorted(idx, key=idx.get)
        AV += [tuple(V[i]) for i in inv]
    AV, AF = np.array(AV), np.array(AF)
    # which way each part's faces face: outward from the torso's axis (or the neck's) for the parts round it; reported,
    # and a part facing in is turned (MD's avatar must face out)
    turned = {}
    part_of = np.array(part_of)
    for pi, part in enumerate(PARTS):
        m = part_of == pi
        T = AF[m]
        if not len(T):
            continue
        n = np.cross(AV[T[:, 1]] - AV[T[:, 0]], AV[T[:, 2]] - AV[T[:, 0]])
        c = AV[T].mean(1)
        tors = np.abs(c[:, 0]) < 0.17 if part in ("body", "shirt") else np.ones(len(c), bool)
        out = c - np.array([0.0, float(np.median(c[tors][:, 1])), 0.0])
        out[:, 2] = 0
        s = float(np.sign(np.sum((n * out).sum(1)[tors])))
        turned[part] = s
        if s < 0:
            AF[m] = AF[m][:, ::-1]
    lines = ["o avatar", "g avatar"] + [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in AV]
    lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in AF]          # MD's frame (x, z, y): the swap mirrors
    (D / "avatar.obj").write_text("\n".join(lines) + "\n")
    np.savez(D / "avatar.npz", V=AV, F=AF, part=part_of, arm=np.array(arm_of), parts=np.array(PARTS))
    bV = got["body"][0]
    aw = got["body"][2]
    arm_pts = bV[(aw > 0.5) & (np.abs(bV[:, 0]) < 0.22) & (bV[:, 2] > 1.2)]
    info = dict(bones={k: [round(c, 4) for c in v] for k, v in bones.items()
                       if any(s in k for s in ("Shoulder_L", "Shoulder_R", "Neck_M", "Chest_M", "Spine", "Elbow_L", "Elbow_R"))},
                armpit_z=round(float(arm_pts[:, 2].min()), 4),          # the shirt script's measure [measured]
                shirt_moved_by_old_waistcoat=pressed, faces_out=turned,
                counts={p: int((part_of == i).sum()) for i, p in enumerate(PARTS)}, vertices=len(AV))
    (D / "body.json").write_text(json.dumps(info, indent=1))
    print("OUT", json.dumps(info))


def draw_sheet():
    """The pattern sheet at 2 px per mm: every piece, each seam's two sides in one colour with its name and lengths,
    cut edges grey, the corners named, a centimetre ruler, the measurements."""
    import cv2
    J = json.loads((D / "sheet.json").read_text())
    pieces = {n: dict(order=pc["order"], corners=pc["corners"], edges={e: np.array(v, float) for e, v in pc["edges"].items()})
              for n, pc in J["pieces"].items()}
    seams = [(nm, tuple(a), tuple(b)) for nm, a, b in J["seams"]]
    path, notes = J["path"], J["notes"]

    def polylen(P):
        return float(np.linalg.norm(np.diff(np.asarray(P), axis=0), axis=1).sum())
    S = 2.0
    gap = 50
    names = list(pieces)
    boxes = {n: (np.vstack(list(pieces[n]["edges"].values())).min(0), np.vstack(list(pieces[n]["edges"].values())).max(0)) for n in names}
    W = sum(boxes[n][1][0] - boxes[n][0][0] + gap for n in names) + gap
    H = max(boxes[n][1][1] - boxes[n][0][1] for n in names) + 330
    img = np.full((int(H * S), int(W * S), 3), 255, np.uint8)
    cols = [(40, 40, 214), (180, 119, 31), (44, 160, 44), (189, 103, 148), (14, 127, 255), (207, 190, 23), (194, 119, 227), (75, 86, 140), (34, 189, 188), (120, 120, 120)]
    colour = {}
    for k, (nm, a, b) in enumerate(seams):
        colour[a] = colour[b] = (cols[k % len(cols)], k + 1, nm)
    x0 = gap
    top = 40
    base = {}
    for n in names:
        mn, mx = boxes[n]
        base[n] = (x0 - mn[0], top + mx[1])

        def Tm(q, n=n):
            return int(round((base[n][0] + q[0]) * S)), int(round((base[n][1] - q[1]) * S))
        poly = np.vstack([pieces[n]["edges"][e][:-1] for e in pieces[n]["order"]])
        cv2.fillPoly(img, [np.array([Tm(q) for q in poly], np.int32)], (234, 243, 247))
        for e in pieces[n]["order"]:
            P = pieces[n]["edges"][e]
            c, num, nm = colour.get((n, e), ((150, 150, 150), None, None))
            cv2.polylines(img, [np.array([Tm(q) for q in P], np.int32)], False, c, 4 if num else 2, cv2.LINE_AA)
            mid = P[len(P) // 2]
            lab = (f"{num} " if num else "") + f"{e} {polylen(P):.0f}"
            cv2.putText(img, lab, (Tm(mid)[0] + 6, Tm(mid)[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.42, c if num else (90, 90, 90), 1, cv2.LINE_AA)
        for cn, e in zip(pieces[n]["corners"], pieces[n]["order"]):
            q = pieces[n]["edges"][e][0]
            cv2.circle(img, Tm(q), 4, (0, 0, 0), -1, cv2.LINE_AA)
        cq = poly.mean(0)
        cv2.putText(img, n, (Tm(cq)[0] - 40, Tm(cq)[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.arrowedLine(img, (Tm(cq)[0], Tm(cq)[1] + 80), (Tm(cq)[0], Tm(cq)[1] + 20), (60, 60, 60), 1, cv2.LINE_AA)
        # the chest line and the centre line
        cv2.line(img, Tm((mn[0], 0)), Tm((mx[0], 0)), (200, 200, 200), 1, cv2.LINE_AA)
        x0 += mx[0] - mn[0] + gap
    y = int((top + max(boxes[n][1][1] - boxes[n][0][1] for n in names) + 30) * S)
    for k in range(0, 31):                               # a 30 cm ruler, a tick each centimetre
        xk = int((gap + k * 10) * S)
        cv2.line(img, (xk, y), (xk, y - (16 if k % 5 == 0 else 9)), (0, 0, 0), 1)
        if k % 5 == 0:
            cv2.putText(img, f"{k}", (xk - 6, y + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.line(img, (int(gap * S), y), (int((gap + 300) * S), y), (0, 0, 0), 1)
    cv2.putText(img, "cm", (int((gap + 306) * S), y + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
    for k, s in enumerate(notes):
        cv2.putText(img, s, (int(gap * S), y + 50 + 19 * k), cv2.FONT_HERSHEY_SIMPLEX, 0.47, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(str(path), img)
    print("sheet", path)


# -------------------------------------------------------------------------------------------------------- MD placement
MD_PROJECT = """
import os, import_api, export_api, utility_api, ApiTypes, pattern_api

def normal(path):
    return os.path.normcase(os.path.realpath(path))

def load_project(path):
    option = ApiTypes.ImportZPRJOption()
    option.bAppend = False
    if not import_api.ImportZprj(path, option):
        raise RuntimeError("Could not open " + path)

def save_project(path):
    export_api.ExportZPrjW(path, False)
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        raise RuntimeError("Could not save " + path)

def check_scene():
    current = normal(utility_api.GetProjectFilePathW())
    factory = (current == normal(FACTORY) and export_api.GetAvatarCount() == 0
               and pattern_api.GetPatternCount() == 0)
    owned = (current.startswith(normal(TRIAL_DIR) + os.sep) and os.path.isfile(current)
             and os.path.basename(os.path.dirname(current)).startswith("run-"))
    if not (factory or owned) or utility_api.CheckZPRJForUnsavedChanges():
        raise RuntimeError("MD has another project or unsaved changes open: " + current)
"""

MD_PREPARE = MD_PROJECT + """
check_scene()
"""

MD_FINISH_PLACEMENT = """
if export_api.GetAvatarCount() != 1:
    log["problem"] = "Expected one collision avatar"
if log.get("problem"):
    save_project(REVIEW_PROJECT)
    load_project(REVIEW_PROJECT)
else:
    save_project(PLACED_PROJECT)
    load_project(PLACED_PROJECT)
"""

MD_DRAPE = MD_PROJECT + """
import fabric_api, time

check_scene()
load_project(PLACED_PROJECT)
if [pattern_api.GetPatternPieceName(p) for p in range(pattern_api.GetPatternCount())] != PANELS:
    raise RuntimeError("The saved placement has unexpected patterns")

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
    sewn = [pattern_api.AddSeamlinePairGroup(a, line_a, b, line_b, True, same)
            for a, line_a, b, line_b, same in PAIRS]
    if not all(sewn):
        raise RuntimeError("Rejected construction stitches: "
                           + repr([pair for pair, ok in zip(PAIRS, sewn) if not ok]))

    # Short paired internal segments constrain the cloth only under the five buttons.
    # Sewing both segments in the same direction pairs their lower and upper ends.
    button_shapes = []
    for button, mark in enumerate(BUTTONS, 1):
        ends = []
        for panel, points in mark:
            child = pattern_api.CreateInternalShapeWithPoints(panel, points, False)
            if child < 0:
                raise RuntimeError("Could not draw button " + str(button) + " on " + PANELS[panel])
            length = pattern_api.GetLineLength(panel, child, 0)
            if abs(length - TACK_LENGTH) > 0.5:
                raise RuntimeError("Unexpected internal shape length for button " + str(button)
                                   + " on " + PANELS[panel] + ": " + repr((child, length)))
            ends.extend([panel, child, 0])
        if not pattern_api.AddSeamlinePairGroup(*ends, True, True):
            raise RuntimeError("Could not fasten button " + str(button))
        button_shapes.append(ends)
    report["button_shapes"] = button_shapes
    report["seam_groups"] = pattern_api.GetSeamlinePairGroupCount()
    if report["seam_groups"] != len(PAIRS) + len(BUTTONS):
        raise RuntimeError("Unexpected count of MD sewing groups: " + str(report["seam_groups"]))
    fi = fabric_api.GetFabricCount(False)
    fabric_api.AddFabric(FABRIC)
    if fabric_api.GetFabricCount(False) != fi + 1:
        raise RuntimeError("Could not add brocade preset: " + FABRIC)
    report["fabric"] = fabric_api.GetFabricName(fi)
    def skin_offset():
        return float(utility_api.GetAvatarProperties(0)["SkinOffsetMM"])

    if abs(skin_offset() - SKIN) > 0.01:
        utility_api.SetAvatarProperties(0, {"SkinOffsetMM": str(SKIN)})
    report["skin_offset_mm"] = skin_offset()
    if abs(report["skin_offset_mm"] - SKIN) > 0.01:
        raise RuntimeError("MD did not apply the requested avatar skin offset")
    for panel, shrink in enumerate(SHRINK):
        fabric_api.AssignFabricToPattern(fi, panel, 1)
        pattern_api.SetParticleDistanceOfPattern(panel, PD)
        pattern_api.SetWidthShrinkagePercentage(panel, shrink)
        pattern_api.SetHeightShrinkagePercentage(panel, shrink)
        pattern_api.SetPatternLayer(panel, int(PANELS[panel] == "front_l"))
        pattern_api.SetAddlThicknessCollision(panel, COLLISION)
    report["collision_mm"] = [pattern_api.GetAddlThicknessCollisionValue(p) for p in range(len(PANELS))]
    utility_api.SetSimulationLayerBasedCollisionDetection(True)
    utility_api.SetSimulationQuality(0, 0)
    export_frame("start")
    done = 0
    for frame in STEPS:
        t = time.time()
        simulated = utility_api.Simulate(frame - done)
        report["frame_" + str(frame)] = dict(ok=bool(simulated), seconds=round(time.time() - t, 1))
        export_frame(frame)
        if not simulated:
            raise RuntimeError("Marvelous Designer reported a simulation error at frame " + str(frame))
        if not done:
            pattern_api.SetPatternLayer(PANELS.index("front_l"), 0)
        done = frame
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
    """Map the draft's button marks onto MD's actual 2D board after the trace has relocated/scaled the panel."""
    import mdsew

    ring, arclength, _ = mdsew.edge_params(outline)
    starts = [s0 for _, _, s0, _ in fit["lines"]]
    in_draft = np.column_stack([np.interp(starts, arclength, axis) for axis in ring.T])
    in_md = np.asarray(placed["pts"])
    draft_origin, md_origin = in_draft.mean(0), in_md.mean(0)
    u, _, vt = np.linalg.svd((in_draft - draft_origin).T @ (in_md - md_origin))
    transform = (u @ vt) / fit["scale"][0]
    offset = md_origin - draft_origin @ transform
    residual = np.linalg.norm(in_draft @ transform + offset - in_md, axis=1)
    if not np.isfinite(residual).all() or residual.max() > 8:
        raise ValueError(f"The traced front moved its draft marks by up to {residual.max():.1f} mm")
    return transform, offset


def button_segments(lap, outlines, placed, fit, order):
    fronts = dict(left=lap["left"], right=lap["piece"])
    mappings = {hand: board_transform(outlines[name], placed[order.index(name)], fit[name])
                for hand, name in fronts.items()}
    buttons = []
    for button in lap["buttons"]:
        pair = []
        for hand, name in fronts.items():
            transform, offset = mappings[hand]
            centre = np.asarray(button[hand])
            dy = TACK_LENGTH_MM * fit[name]["scale"][0] / 2
            mark = (centre + [[0, -dy], [0, dy]]) @ transform + offset
            points = [(float(x), float(y), 0) for x, y in mark]
            pair.append((order.index(name), points))
        buttons.append(pair)
    return buttons


def check_frame(path):
    import mdsew

    v, uv, groups = mdsew.read_drape(path)
    panels = {name: faces for name, faces in groups.items() if faces}
    if set(panels) != set(PANELS) or not (np.isfinite(v).all() and np.isfinite(uv).all()):
        raise SystemExit(f"Unexpected panels or coordinates in {path.name}: {list(panels)}")
    vertex_sets = [set(i for face in faces for i, _ in face) for faces in panels.values()]
    if sum(map(len, vertex_sets)) != len(set.union(*vertex_sets)):
        raise SystemExit(f"MD welded panel vertices across the lap or construction seams in {path.name}")
    if any(len(face) != 3 or any(i < 0 or i >= len(v) or u < 0 or u >= len(uv) for i, u in face)
           for faces in panels.values() for face in faces):
        raise SystemExit(f"Expected UV-mapped triangles in {path.name}")
    return {name: len(faces) for name, faces in panels.items()}


def place(o):
    import mdsew

    tag, run = trial_dir(o)
    dry = o.get("dry") == "1"
    steps = [int(n) for n in o.get("steps", "100,300,600").split(",")]
    if sorted(set(steps)) != steps or steps[0] <= 0:
        raise SystemExit("Simulation frames must be positive and strictly increasing.")
    pd = float(o.get("pd", "8"))
    collision = float(o.get("collision", "0.75"))
    skin = float(o.get("skin", "3"))
    if not all(map(math.isfinite, [pd, collision, skin])) or pd <= 0 or min(collision, skin) < 0:
        raise SystemExit("Particle distance must be positive. Collision thickness and skin offset must be nonnegative.")
    # 2025.2 can split one traced back at the centre-back taper. A symmetry copy keeps the fully traceable side.
    mirrored = o.get("mirror_back", "")
    if mirrored not in ("", "l", "r"):
        raise SystemExit("mirror_back must name l or r.")
    mirrors = [(f"back_{mirrored}", "back_r" if mirrored == "l" else "back_l")] if mirrored else []
    order = mdsew.placed_order(PANELS, mirrors)
    fabric = FABRIC_DIR / (o.get("fabric", BROCADE) + ".zfab")
    inputs = ["avatar.obj", "avatar.npz", "body.json", "outlines.json", "seams.json", "design.json",
              "pattern.json", "placed.npz", *(f"{name}.obj" for name in PANELS)]
    missing = [str(p) for p in [*(D / n for n in inputs), fabric, MD_EMPTY] if not p.is_file()]
    if missing:
        raise SystemExit("Missing trial inputs: " + ", ".join(missing))
    outlines = json.loads((D / "outlines.json").read_text())
    spec = json.loads((D / "seams.json").read_text())
    if set(outlines) != set(PANELS) or len(spec["seams"]) < 9 or len(spec["lap"]["buttons"]) != 5:
        raise SystemExit("Expected four panel outlines, at least nine construction seam runs and five paired button marks.")

    if run.exists():
        raise SystemExit(f"Trial {tag} already exists. Use a new tag to preserve it.")
    run.mkdir(exist_ok=False)
    for name in inputs:
        shutil.copy2(D / name, run / name)
    clean = run / "waistcoat-empty.zprj"
    shutil.copy2(MD_EMPTY, clean)
    project = run / f"waistcoat-md-{tag}.zprj"
    placement = run / "waistcoat-placement.zprj"
    prefix = run / f"drape-{tag}-"
    shared = mdsew.md_vars(FACTORY=MD_EMPTY.as_posix(), TRIAL_DIR=D.as_posix(), PANELS=order,
                          PLACED_PROJECT=placement.as_posix(), REVIEW_PROJECT=(run / "waistcoat-recovery.zprj").as_posix())
    args = mdsew.md_vars(CLEAN=clean.as_posix(), AVATAR=(run / "avatar.obj").as_posix(),
                        OBJS=[(run / f"{name}.obj").as_posix() for name in PANELS], ORDER=PANELS, MIRRORS=mirrors, NAMES=order)
    body = mdsew.PLACE.replace("    import_api.ImportOBJ(path, o)",
                                "    before = pattern_api.GetPatternCount()\n"
                                "    import_api.ImportOBJ(path, o)\n"
                                "    if pattern_api.GetPatternCount() != before + 1:\n"
                                "        log['problem'] = 'MD could not trace the flat outline of ' + path\n"
                                "        break")
    body = body.replace("in MIRRORS:", "in (MIRRORS if not log.get('problem') else []):")
    reply = mdsew.md(shared + args + MD_PREPARE + body + MD_FINISH_PLACEMENT, 180)
    (run / "placement.json").write_text(json.dumps(reply, indent=2), encoding="utf-8")
    placement_log = reply.get("result") or {}
    if reply.get("error") or placement_log.get("problem") or reply.get("dialogs"):
        raise SystemExit(f"MD placement needs attention. See {run / 'placement.json'}")
    placed = placement_log["pieces"]
    if len(placed) != len(PANELS):
        raise SystemExit(f"MD imported {len(placed)} patterns. Expected {len(PANELS)}.")
    pairs, fit, seams = mdsew.sew_by_position(outlines, placed, order, spec["seams"], by="arc", slack=10.0,
                                             prefer={n: mdsew.uv_winding(run / f"{n}.obj") for n in order})
    print("\n".join(seams), flush=True)
    shrink = mdsew.shrinkage(fit, order)
    trial_log = dict(seams=seams, construction_pairs=pairs, shrinkage_pct=dict(zip(order, shrink)), mirrors=mirrors,
                     corner_error_mm={name: fit[name]["worst"] for name in PANELS}, particle_distance_mm=pd,
                     collision_mm=collision, skin_offset_mm=skin, fabric=fabric.stem, frames=steps)
    log_path = run / "trial.json"
    log_path.write_text(json.dumps(trial_log, indent=2), encoding="utf-8")
    if any(min(map(int, re.findall(r"(\d+)%", seam))) < MIN_SEAM_COVER for seam in seams):
        raise SystemExit(f"Some construction seams cover less than {MIN_SEAM_COVER}% of the cut edge. See {log_path}")
    buttons = button_segments(spec["lap"], outlines, placed, fit, order)
    trial_log["button_segments"] = buttons
    log_path.write_text(json.dumps(trial_log, indent=2), encoding="utf-8")
    if dry:
        print("MD placement and stitch plan saved in", run)
        return

    args = mdsew.md_vars(PAIRS=pairs, BUTTONS=buttons, TACK_LENGTH=TACK_LENGTH_MM, SHRINK=shrink, PD=pd, SKIN=skin,
                        COLLISION=collision, FABRIC=fabric.as_posix(), STEPS=steps, DRAPE=prefix.as_posix(),
                        FINAL_PROJECT=project.as_posix())
    reply = mdsew.md(shared + args + MD_DRAPE, 900)
    trial_log["simulation"] = reply
    log_path.write_text(json.dumps(trial_log, indent=2), encoding="utf-8")
    if reply.get("error") or (reply.get("result") or {}).get("problem") or reply.get("dialogs"):
        raise SystemExit(f"MD sewing or simulation needs attention. See {log_path}")
    trial_log["triangles"] = {str(frame): check_frame(run / f"drape-{tag}-{frame}.obj")
                              for frame in ["start", *steps]}
    log_path.write_text(json.dumps(trial_log, indent=2), encoding="utf-8")
    print("MD project and frame exports saved in", run)


def blender(args, blend=None, timeout=1800):
    cmd = [str(BLENDER), "--background"] + ([str(blend)] if blend else []) + ["--python-exit-code", "1", "--python"] + args
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    out = [ln for ln in (r.stdout + r.stderr).splitlines() if ln.startswith(("OUT", "Traceback", "  File", "Error", "PROBLEM"))
           or "Error" in ln or "error" in ln.lower()[:40]]
    print("\n".join(out))
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit(r.returncode)


if __name__ == "__main__":
    if "--" in sys.argv:                                   # inside Blender
        inner = sys.argv[sys.argv.index("--") + 1:]
        if inner and inner[0] == "avatar":
            avatar_in_blender()
        else:
            raise SystemExit("inside Blender: avatar")
    else:
        cmd = sys.argv[1] if len(sys.argv) > 1 else ""
        if cmd == "avatar":
            blender([str(Path(__file__).resolve()), "--", "avatar"], WORKBENCH)
        elif cmd == "pattern":
            blender([str(PATTERN_SCRIPT), "--"] + sys.argv[2:])
            draw_sheet()
        elif cmd == "place":
            place(opts(sys.argv[2:]))
        elif cmd == "measure":
            o = opts(sys.argv[2:])
            tag, run = trial_dir(o)
            trial = json.loads((run / "trial.json").read_text(encoding="utf-8"))
            frame = int(o.get("frame", trial["frames"][-1]))
            report = run / f"measure-{tag}-{frame}.json"
            blender([str(MEASURE_SCRIPT), "--", str(run / f"drape-{tag}-{frame}.obj"),
                     "--start", str(run / f"drape-{tag}-start.obj"), "--frame", str(frame), "--directory", str(run),
                     "--output", str(report)])
            print("Drape fit measurements saved in", report)
        else:
            raise SystemExit(__doc__)
