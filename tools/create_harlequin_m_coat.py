"""Harlequin Body Type 2 (HUM_M): Larian's coat HUM_M_CLT_Jacket_C, changed as little as possible, over our suit.

The user (2026-12-10): "modify Ramona's as little as possible to avoid a lot of rework"; the source picture is only a
rough guideline. Route: cut from a real garment (AGENTS.md, "Building a garment piece"): Larian's HUM_M_CLT_Jacket_C,
the coat the NPC Ramona Flintsplitter wears (found through FearTaylor's Camp Clothes; docs/developer-handbook.md,
2026-12-09, "Cut from game garments first"). No Marvelous Designer, no new pieces, no re-skinning, no generated cloth.

What is kept of Larian's coat: every vertex, face, UV, vertex colour, custom (split) normal and skin weight of
HUM_M_CLT_Jacket_C_Mesh (5,988 vertices, 10,082 triangles, 35 joints, all of them bones of the workbench rig), so its
collar, length (hem at z 0.278 m, mid-calf), cuffs, button row (10 buttons down her right front, 2 on each cuff) and
both walls (outside and lining) are Larian's. Her own shirt (HUM_M_CLT_Jacket_C_Shirt_Mesh) and both _LOD1 meshes are
dropped. What is ours: only where one of our suit pieces comes through the coat's inner face at rest, the coat moves
OUTWARD there, by one smooth field over space (the same move for both walls at one place, so the walls keep their
spacing; never inward, so the hanging cloth never follows the body into a hollow). The suit objects (HQM_*) are read,
never changed.

Objects: HQM_Coat (collection HQM_Coat), on the workbench's Armature with Larian's weights; the coat exactly as it
ships, kept as the baseline for every check, as ref_Larian_Jacket_C in collection ref_HQM_Coat (excluded from the view
layer). Re-running starts again from Larian's file.

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_coat.py -- [--save] [--no-fix] [--json=<file>] [--leave=<word>,...]

--leave: suit places (suit_place()) whose pokes are left for the report instead of moved for; LEAVE by default
(below); --leave= moves for everything. --sigma=<mm>, --clear=<mm> override SIGMA and CLEAR.

Where the numbers come from:
- SRC, MESH: the coat's extract (reference/game/vanilla/ftcc-ramona/), mesh named in the glTF.
- The hem at z 0.278 and the counts above: read from the extract on import [measured, 2026-12-10].
- CLEAR 1.5 mm [mine]: the least gap left between a suit surface and the coat's inner face at rest after the fix. The
  suit's own layers sit 0.25-2 mm apart (skinning.md, "Sub-millimetre layers"); more than that would move the coat
  further than the smallest change needs.
- SIGMA 45 mm [mine]: how far one move spreads; each round's envelope is then blurred over space by SIGMA / 2. Tried
  30 mm first (the Hello Owlie jacket's lift, tools/create_hello_owlie_jacket_base.py): the collar's stand and fall
  came apart by up to 9.4 mm and the walls' spacing changed by 2.1 mm (p99); at 45 mm, 6.8 and 1.2, for the same
  largest move (25-26 mm, the collar) [measured 2026-12-10].
- REACH 45 mm [mine]: how far a ray from a suit vertex looks inward for the coat's faces. The ray stops at the skin,
  so it never reaches the coat on the far side of a limb. At 30 mm the deepest pokes read as 30 (capped); 45 and
  60 mm read the same (Larian's sleeve 37.3 mm, the jabot 38.9) [measured 2026-12-10].
- NEAR 1 mm [mine]: within this of the skin, a suit vertex's outward direction is the skin's normal, not the line from
  the skin to it.
- SKIRT_Z 1.10 m [mine]: below this (at rest) the coat is its skirt; above the belt at 1.13 (HQM_Belt).
- LEAVE: the suit places whose pokes are reported, not moved for. The shirt's sleeves (poet sleeves) stand up to
  31 mm outside Larian's fitted sleeve along its whole length, under the arm and at the cuff; moving the coat for
  them took the cuffs out by up to 55 mm, changed the walls' spacing by up to 19 mm and took the coat's own crossings
  from 439 to 919 pairs [measured, --leave= run, 2026-12-10]: the shirt is too bulky there for this coat, a choice for
  the user, not a fix. The jabot (30 mm through the collar's front point and the front edge, his left) is a question
  of which lies on top, which opening the fronts would settle. --leave= (empty) moves for everything.

Stage 2, the sleeves (the user, 2026-12-10: widen the coat's sleeves, not slim the shirt):

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_coat.py -- --step=sleeves [--save] [--dry] [--armhole=<mm>] [--json=<file>]

works on the saved HQM_Coat, never re-importing. The first run keeps the coat as stage 1 left it as
ref_HQM_Coat_torso_fit (excluded collection ref_HQM_Coat); every later run starts again from that copy. widen_sleeves():
each sleeve, cuff and cuff buttons included, scaled radially about the arm's own axis (arm_axis(): the upper-arm and
forearm bone lines at rest, blended over the elbow), one factor per station along the arm, the same curve on both
arms, from measurement (sleeve_needs()). Where the numbers come from:
- CLEAR 1.5 mm [mine], as stage 1: the gap left between the shirt sleeve and the coat's innermost face.
- STATION 10 mm, F_SIGMA 20 mm [mine]: the factor is measured per 1 cm of arm and smoothed upward (a running maximum
  over +-F_SIGMA, then a gaussian of F_SIGMA), so it never falls below a measured need and changes over a few cm.
- ELBOW_BLEND 30 mm [mine]: the two bone lines meet over +-30 mm about the elbow's bisecting plane.
- ARMHOLE 40 mm [mine]: the factor fades from 1 at Larian's own torso/arm weight split (cloth distance from the
  vertices weighted under half to the arm) to full over 40 mm of cloth, so the torso fit, the shoulder seam and the
  armpit stay as stage 1 left them. Tried 60 mm: the same worst need left in the fade (factor 1.27 short) on 49 shirt
  vertices against 35 at 40 mm. Larian's own weight blend runs 110 mm along the cloth; fading over all of it would
  leave the shirt's sleeve head (2-10 cm from the shoulder joint) through the coat [measured, dry runs 2026-12-10].
- B_FULL 0.9 [mine]: a shirt vertex counts toward its station's factor only where the fade is at least this full;
  dividing the need by a small fade took the whole upper arm to 1.5 (139 mm against the shirt's 110).
- BUTTON 25 mm [mine]: parts smaller than this across (the cuff buttons, 15-19 mm) move rigidly with the cloth under
  them; every other part scales. Larian's 90-vertex cuff lining and 18-vertex disc inside the cuff are cloth: kept
  rigid (by vertex count), the lining stayed inside the shirt by 37 mm.

Stage 3 B, his left front (2026-12-10, coat-r3):

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_coat.py -- --step=front [--save] [--dry] [--fade=220] [--zsig=10] [--json=<file>]

keeps the coat as stage 2 left it as ref_HQM_Coat_sleeves_fit and restarts from it on re-runs (re-running
--step=sleeves would restore stage 1's copy and undo this). widen_left_front(): his left front edge and collar point
slide out round the body along the coat's own surface until each height's edge stands as far from the centre as his
right edge (front_edges(): rays straight back from the front every 0.5 mm of x), so the jabot clears his left as it
clears his right; then stage 1's fix() once more for what the moved front pokes into (the waistcoat's shoulder and,
after fix-r4, its raised back neckline), leaving the shirt's sleeves, cuffs and armpits. Where the numbers come from:
- FRONT_Z 1.40-1.70 m: the heights where the fronts' edges were measured (the jabot spans 1.43-1.63).
- FRONT_ZSIG 10 mm [mine]: the edge move per 2.5 mm of height smoothed up over +-10 mm. 20 mm opened his left
  7-12 mm wider than his right at 150-155 cm.
- FRONT_FADE 220 mm [mine]: the move fades over this much cloth from the edge (smoothstep). 100 mm compressed the
  front to 0.45 of its length along the slide; at 220 the least is 0.68 (p1 0.74).
- T_SMOOTH 25 mm [mine]: the slide's direction is averaged over this radius, without the edge's rim faces, so both
  walls, the facing and the collar's layers at one place slide alike. Per vertex, it parted the collar point's layers
  by 50 mm.

Stage 4, one smooth sleeve (2026-12-10, coat-r4), replaces stage 2's sleeves:

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_coat.py -- --step=sleeves-smooth [--save] [--dry] [--json=<file>]
  then --step=front --save again (the step removes ref_HQM_Coat_sleeves_fit, so the front step keeps the new sleeves
  and reapplies stage 3 B and its field exactly).

smooth_sleeves() restarts from ref_HQM_Coat_torso_fit and lets each sleeve out by an OFFSET d(s) along the arm, not a
scale: r -> r + d(s) B from the arm's axis. Stage 2's factor dipped to 1.12 at 34 cm between 1.35 and 1.57, which read
as a forearm tube telescoped into the upper sleeve, and its x2 at the cuff doubled Larian's cuff flare (the cuff's top
stood 190-212 mm off the axis). d(s) is chosen on the radius: Larian's median sleeve radius (the larger arm per
station, smoothed) plus the measured need, made non-rising toward the wrist and no steeper than Larian's own steepest
taper, smoothed and lifted back to the need; the same d(s) on both arms. Where the numbers come from:
- S_LO 8 cm: the profile is shaped from here; above it the armhole fade B rules (as stage 2).
- PROF_ST 5 mm, PROF_WIN +-20 mm, PROF_SIG 15 mm [mine]: Larian's mesh is coarse, its per-cm median wobbles 5-7 mm.
- The taper limit: Larian's own steepest taper on that smoothed profile, 3.0 mm per cm (measured each run). A cut
  sleeve keeps the taper its pattern gives it; ours may taper less, never more.
- CUFF_FLARE_R 75 mm: the cuff's top is the first place past 38 cm where Larian's cloth stands this far out (its
  turned-back cuff 83-108 mm, the forearm under 62): 43.5 cm.
- CUFF_JOIN 50 mm [mine]: the tube's offset joins the cuff's over this much arm below the cuff's top (20 mm: the
  cuff's layers crossed). flat_cuff: one offset (the cuff's largest need) for the whole turned-back cuff, since its
  layers lie a few mm apart along the arm and an offset that varies there shears one through the other (cuff
  self-crossings 115 + 132 varying, 84 + 65 flat; Larian's own 78 + 78).
- DISC 40 vertices: Larian's 18-vertex disc closing each sleeve inside the cuff is not counted as cloth to clear (the
  shirt's hand end passes through it whatever the offset; counting it took the cuff's offset from 37 to 142 mm).
- INNER_R 20 mm: inside this radius (that disc) the offset scales in, so the disc keeps its centre.
- Buttons move rigidly by the offset at their own centre along their own direction from the axis (the nearest
  cloth vertex's move sank the cuff buttons into the cuff).
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

MM = 0.001
SRC = ROOT / "reference/game/vanilla/ftcc-ramona/HUM_M_CLT_Jacket_C/HUM_M_CLT_Jacket_C.gltf"
MESH = "HUM_M_CLT_Jacket_C_Mesh"
COAT, REF = "HQM_Coat", "ref_Larian_Jacket_C"
COLL, REF_COLL = "HQM_Coat", "ref_HQM_Coat"
CLEAR = 1.5 * MM
SIGMA = 45.0 * MM
REACH = 45.0 * MM
NEAR = 1.0 * MM
SKIRT_Z = 1.10
LEAVE = ("shirt sleeve", "shirt cuff", "shirt armpit", "jabot")
BODY = "HUM_M_NKD_Body_A_Mesh"
# the suit as worn in game under the coat: the Costume's Body Type 2 top and trousers, and the boots
SUIT = ["HQM_Shirt", "HQM_Collar", "HQM_Waistcoat", "HQM_Buttons", "HQM_Cravat",
        "HQM_Trousers", "HQM_Waistband", "HQM_Belt", "HQM_Buckle",
        "HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle"]
LEGS = ["HQM_Trousers", "HQM_Waistband", "HQM_BootShell", "HQM_BootSole", "HQM_BootStrap", "HQM_BootBuckle"]
# the body regions the suit and boots hide in game (tools/check_harlequin_m_poses.py, MASK "suit" and "boots")
SUIT_MASK = (50, 30, 65, 80, 110, 130, 185, 15, 36, 150)


# ---- places ---------------------------------------------------------------------------------------------------
def suit_place(piece, p, region=0):
    """A plain name for where a suit vertex is (rest position p; +x his left, +y front, z up)."""
    side = "his left" if p.x > 0 else "his right"
    if piece in ("HQM_Waistcoat", "HQM_Buttons"):
        part = "front" if p.y > 0.04 else "back" if p.y < -0.04 else "side"
        return f"waistcoat {part}" + ("" if part != "side" else f" {side}")
    if piece == "HQM_Cravat":
        return "jabot" if region == 41 or p.z < 1.585 else "cravat band"
    if piece == "HQM_Collar":
        return "stock (shirt collar)"
    if piece == "HQM_Shirt":
        if abs(p.x) > 0.50:
            return f"shirt cuff {side}"
        if abs(p.x) > 0.21:
            return f"shirt sleeve {side}"
        if abs(p.x) > 0.15 and 1.30 < p.z < 1.50:
            return f"shirt armpit {side}"
        return "shirt neck" if p.z > 1.56 else "shirt body"
    if piece in ("HQM_Belt", "HQM_Buckle"):
        return "belt buckle" if piece == "HQM_Buckle" or (abs(p.x) < 0.05 and p.y > 0.1) else "belt"
    if piece in ("HQM_Trousers", "HQM_Waistband"):
        return "trousers " + ("waist" if p.z > 1.05 else "seat/hips" if p.z > 0.85 else "thigh" if p.z > 0.55
                              else "knee/shin") + f" {side}"
    return f"boot {side}"


def coat_place(p):
    side = "his left" if p.x > 0 else "his right"
    if p.z > 1.55 and abs(p.x) < 0.18:
        return "collar"
    if abs(p.x) > 0.19 and p.z > 1.15:
        return f"sleeve {side}" + (" cuff" if abs(p.x) > 0.52 else "")
    if p.z < SKIRT_Z:
        return f"skirt {'front' if p.y > 0 else 'back'} {side}"
    return f"body {'front' if p.y > 0 else 'back'} {side}"


def cell(p, size=0.02):
    return tuple(round(round(c / size) * size, 2) for c in p)


# ---- meshes as arrays ---------------------------------------------------------------------------------------------
def mesh_now(o, dg=None):
    """World vertices and loop triangles, posed when dg is given (the armature modifier), at rest otherwise."""
    if dg is None:
        V, T = ml.world_mesh(o, True)
        return [Vector(v) for v in V], T
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    m.calc_loop_triangles()
    V = [o.matrix_world @ v.co for v in m.vertices]
    T = [tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return V, T


def vertex_regions(o):
    attr = o.data.attributes.get("HQM_Region")
    out = [0] * len(o.data.vertices)
    if attr is not None and attr.domain == "FACE":
        for p in o.data.polygons:
            for i in p.vertices:
                out[i] = attr.data[p.index].value
    return out


def visible_body(body, codes=SUIT_MASK):
    """Indices of the body's loop triangles NOT hidden by the suit and boots in game."""
    code = ml.body_region_codes(body, codes[0])
    hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in codes)}
    body.data.calc_loop_triangles()
    return [k for k, t in enumerate(body.data.loop_triangles) if not all(i in hid for i in t.vertices)]


# ---- the measure: suit vertices outside the coat's inner face ---------------------------------------------------
def anchors(suit_objs, body):
    """Per suit vertex at rest, its own skin: the nearest body triangle and the point on it. In a pose the vertex's
    outward direction is taken from that same skin, moved with the body, not from whatever skin is nearest then: with
    the arm against the side, the nearest skin to the waistcoat's side is the arm's, and the ray went into the arm
    through the coat's sleeve (a poke that was not there; HUM_M idle, 2026-12-10)."""
    bV, bT = mesh_now(body)
    skin = BVHTree.FromPolygons(bV, bT, all_triangles=True)
    out = {}
    for o in suit_objs:
        rows = []
        for p in mesh_now(o)[0]:
            q, _, k, _ = skin.find_nearest(p, 0.3)
            rows.append(None if q is None else (k, q))
        out[o.name] = rows
    return out, bV


def poke(coatV, coatT, bodyV, bodyT, suit, clear=0.0, anchor=None):
    """For each suit vertex under the coat: how far it is OUTSIDE the coat's inner face (mm, > 0 pokes through), and,
    with clear > 0, the needs: (point on the coat's inner face, outward direction, how far the coat must move out so
    the vertex sits `clear` inside it, the vertex's place).

    The outward direction is the line from the nearest skin point to the vertex (the skin's normal within NEAR of
    it). A ray goes INWARD from the vertex: every coat face it meets before the skin (within REACH) lies inside the
    vertex, whichever way the face points (the coat is double-walled on the body, single-walled in places), so the
    vertex is outside the coat's innermost face by the distance to the last of them. If the skin comes first, the
    vertex is under the coat or not covered by it at all. A second ray goes outward to the first coat face, for the
    clearance.
    suit: {name: (V, T, places)}; returns {name: [(depth_m, vertex, place)]}, needs."""
    nc = len(coatT)
    tree = BVHTree.FromPolygons(list(coatV) + list(bodyV), list(coatT) + [tuple(i + len(coatV) for i in t) for t in bodyT],
                                all_triangles=True)
    skin = BVHTree.FromPolygons(bodyV, bodyT, all_triangles=True)
    coat = BVHTree.FromPolygons(coatV, coatT, all_triangles=True)
    out, needs = {}, []
    for name, (V, T, places) in suit.items():
        res = []
        for i, p in enumerate(V):
            if coat.find_nearest(p, REACH + 0.01)[0] is None:
                continue
            if anchor is not None:                            # its own skin, carried into the pose
                a = anchor[0][name][i]
                if a is None:
                    continue
                k, q0 = a
                t = bodyT[k]
                A = [anchor[1][j] for j in t]
                B = [bodyV[j] for j in t]
                q = geometry.barycentric_transform(q0, A[0], A[1], A[2], B[0], B[1], B[2])
                n = (B[1] - B[0]).cross(B[2] - B[0]).normalized()
                dist = (p - q).length
            else:
                q, n, _, dist = skin.find_nearest(p, 0.3)
                if q is None:
                    continue
            d = (p - q).normalized() if dist > NEAR and (p - q).dot(n) > 0 else n
            o, travelled, depth = p.copy(), 0.0, None
            while travelled < REACH:                          # inward, to the skin
                h = tree.ray_cast(o, -d, REACH - travelled)
                if h[0] is None or h[2] >= nc:
                    break
                travelled += h[3]
                depth = travelled                             # a coat face between this vertex and the skin
                o = h[0] - d * 1e-5
            if depth is not None:
                res.append((depth, i, places[i]))
                if clear:
                    needs.append((p - d * depth, d, depth + clear, places[i]))
                continue
            if clear:                                        # under the coat: is it at least `clear` inside it?
                h = coat.ray_cast(p + d * 1e-5, d, clear)
                if h[0] is not None:
                    needs.append((h[0], d, clear - h[3], places[i]))
        out[name] = res
    return out, needs


def summarize(res, V0=None):
    """{name: {count, max_mm, worst place, by place}} from poke() results."""
    s = {}
    for name, rows in res.items():
        if not rows:
            continue
        by = {}
        for dep, i, pl in rows:
            e = by.setdefault(pl, [0, 0.0])
            e[0] += 1
            e[1] = max(e[1], round(dep / MM, 1))
        w = max(rows)
        s[name] = dict(vertices=len(rows), max_mm=round(w[0] / MM, 1), worst=w[2],
                       worst_at=cell(V0[name][w[1]]) if V0 else None,
                       by_place=dict(sorted(by.items(), key=lambda e: -e[1][1])))
    return s


def keyed(V, T):
    key = [(round(v.x, 6), round(v.y, 6), round(v.z, 6)) for v in V]
    return [{key[i] for i in t} for t in T]


def tri_pairs(VA, TA, VB, TB):
    return BVHTree.FromPolygons(VA, TA, all_triangles=True).overlap(BVHTree.FromPolygons(VB, TB, all_triangles=True))


def self_pairs(V, T):
    t = BVHTree.FromPolygons(V, T, all_triangles=True)
    sets = keyed(V, T)
    return [(a, b) for a, b in t.overlap(t) if a < b and not (sets[a] & sets[b])]


def by_place(pairs, T, V0, place=coat_place):
    out = {}
    for a, _ in pairs:
        pl = place(sum((V0[i] for i in T[a]), Vector()) / 3)
        out[pl] = out.get(pl, 0) + 1
    return dict(sorted(out.items(), key=lambda e: -e[1]))


def inside_body(V, V0, bodyV, bodyT, vis_tris, edge_tris):
    """Coat vertices more than 1.5 mm inside the visible body (as check_harlequin_m_poses.py counts them)."""
    keep = [bodyT[k] for k in vis_tris]
    t = BVHTree.FromPolygons(bodyV, keep, all_triangles=True)
    rows = []
    for i, p in enumerate(V):
        q, n, k, _ = t.find_nearest(p, 0.05)
        if q is None or vis_tris[k] in edge_tris:
            continue
        o = (p - q).dot(n)
        if o < -0.0015 and -o > 0.5 * (p - q).length:
            rows.append((-o, i))
    if not rows:
        return dict(vertices=0)
    w = max(rows)
    return dict(vertices=len(rows), max_mm=round(w[0] / MM, 1), worst=coat_place(V0[w[1]]), worst_at=cell(V0[w[1]]))


def measure(coat_obj, suit_objs, body, dg=None, vis=None, rest=None, anchor=None):
    """Everything the stage reports for one coat in one pose (rest when dg is None)."""
    cV, cT = mesh_now(coat_obj, dg)
    bV, bT = mesh_now(body, dg)
    rest = rest or {}
    c0 = rest.get(coat_obj.name) or cV
    suit, V0 = {}, {}
    for o in suit_objs:
        V, T = mesh_now(o, dg)
        V0[o.name] = rest.get(o.name) or V
        reg = vertex_regions(o)
        suit[o.name] = (V, T, [suit_place(o.name, V0[o.name][i], reg[i]) for i in range(len(V))])
    res, _ = poke(cV, cT, bV, bT, suit, anchor=anchor)
    out = dict(suit_outside_coat_inner_face=summarize(res, V0))
    pairs = {}
    skirt = {k for k, t in enumerate(cT) if max(c0[i].z for i in t) < SKIRT_Z}
    skirt_legs = {}
    for o in suit_objs:
        V, T, _ = suit[o.name]
        pp = tri_pairs(cV, cT, V, T)
        if pp:
            pairs[o.name] = dict(pairs=len(pp), where=by_place(pp, cT, c0))
        if o.name in LEGS:
            sp = [x for x in pp if x[0] in skirt]
            if sp:
                skirt_legs[o.name] = len(sp)
    out["coat_x_suit_triangle_pairs"] = pairs
    out["skirt_x_trousers_boots_pairs"] = skirt_legs
    out["skirt_legs_outside_coat"] = {n: v for n, v in out["suit_outside_coat_inner_face"].items() if n in LEGS}
    sp = self_pairs(cV, cT)
    out["coat_self_pairs"] = dict(pairs=len(sp), where=by_place(sp, cT, c0))
    if vis is not None:
        vis_tris, edge_tris = vis
        keep = [bT[k] for k in vis_tris]
        pp = tri_pairs(cV, cT, bV, keep)
        out["coat_x_visible_body"] = dict(pairs=len(pp), where=by_place(pp, cT, c0),
                                          inside=inside_body(cV, c0, bV, bT, vis_tris, edge_tris))
    return out


def body_edges(body, vis_tris):
    """Visible-body triangles on its open edges (where the hidden regions were cut away)."""
    body.data.calc_loop_triangles()
    T = [tuple(body.data.loop_triangles[k].vertices) for k in vis_tris]
    cnt = {}
    for t in T:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            k = (min(a, b), max(a, b))
            cnt[k] = cnt.get(k, 0) + 1
    return {vis_tris[j] for j, t in enumerate(T)
            if any(cnt[(min(a, b), max(a, b))] == 1 for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])))}


# ---- import ---------------------------------------------------------------------------------------------------
def import_coat(rig, report):
    for name in (COAT, REF, TORSO_FIT):     # a fresh import makes stage 1's kept coat stale
        if name in bpy.data.objects:
            me_ = bpy.data.objects[name].data
            bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
            if me_.users == 0:
                bpy.data.meshes.remove(me_)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    new = [o for o in bpy.data.objects if o not in before]
    jk = next(o for o in new if o.name == MESH)
    arm = next(o for o in new if o.type == "ARMATURE")
    diffs = sorted(((arm.matrix_world @ b.head_local - rig.matrix_world @ rig.data.bones[b.name].head_local).length, b.name)
                   for b in arm.data.bones if b.name in rig.data.bones)
    report["bind_vs_workbench_rest"] = dict(bones=len(diffs), largest_mm=round(diffs[-1][0] / MM, 2), bone=diffs[-1][1])
    missing = [g.name for g in jk.vertex_groups if g.name not in rig.data.bones]
    assert not missing, f"coat bones not in the workbench rig: {missing}"
    mw = jk.matrix_world.copy()
    for o in new:
        if o is not jk:
            d, kind = o.data, o.type
            bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0:
                (bpy.data.armatures if kind == "ARMATURE" else bpy.data.meshes).remove(d)
    jk.parent = rig
    jk.matrix_world = mw
    jk.matrix_parent_inverse.identity()
    for m in list(jk.modifiers):
        jk.modifiers.remove(m)
    jk.modifiers.new("Armature", "ARMATURE").object = rig
    me = jk.data
    mat = bpy.data.materials.get("HQM_Coat") or bpy.data.materials.new("HQM_Coat")
    me.materials.clear()
    me.materials.append(mat)
    jk.name, me.name = COAT, COAT
    jk["base"] = MESH
    jk["source"] = str(SRC.relative_to(ROOT)).replace("\\", "/")
    for c in list(jk.users_collection):
        c.objects.unlink(jk)
    for cname, hide in ((COLL, False), (REF_COLL, True)):
        if cname not in bpy.data.collections:
            bpy.context.scene.collection.children.link(bpy.data.collections.new(cname))
    bpy.data.collections[COLL].objects.link(jk)
    ref = jk.copy()
    ref.data = me.copy()
    ref.name, ref.data.name = REF, REF
    ref["note"] = "Larian's coat exactly as it ships: the baseline for the coat's checks. Do not edit."
    bpy.data.collections[REF_COLL].objects.link(ref)
    lc = bpy.context.view_layer.layer_collection.children[REF_COLL]
    lc.exclude = True
    bpy.data.collections[REF_COLL].hide_render = True
    P = np.array([tuple(mw @ v.co) for v in me.vertices])
    report["coat"] = dict(vertices=len(me.vertices), triangles=sum(len(p.vertices) - 2 for p in me.polygons),
                          joints=len(jk.vertex_groups), uv=[u.name for u in me.uv_layers],
                          colours=[c.name for c in me.color_attributes],
                          custom_normals="custom_normal" in me.attributes,
                          hem_z=round(float(P[:, 2].min()), 3), top_z=round(float(P[:, 2].max()), 3))
    return jk, ref


# ---- the fix: the coat out by one smooth field ------------------------------------------------------------------
def islands(polys, nv):
    """Per vertex, the index of its connected part, and each part's vertex count."""
    parent = list(range(nv))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for f in polys:
        for b in f[1:]:
            ra, rb = root(f[0]), root(b)
            if ra != rb:
                parent[rb] = ra
    comp = [root(i) for i in range(nv)]
    size = {}
    for c in comp:
        size[c] = size.get(c, 0) + 1
    return comp, size


def wall_gaps(V, polys, skin):
    """Per face of the coat's inner wall (its normal toward the skin), the distance out along the face's reverse normal
    to the back of the outer wall, within 20 mm; None where there is no outer wall behind it (a single layer). The
    buttons and cuff ornaments (parts under 100 vertices) are solids, not walls, and are left out."""
    tree = BVHTree.FromPolygons(V, polys)
    comp, size = islands(polys, len(V))
    out = {}
    for k, f in enumerate(polys):
        if size[comp[f[0]]] < 100:
            continue
        c = sum((V[i] for i in f), Vector()) / len(f)
        n = (V[f[1]] - V[f[0]]).cross(V[f[2]] - V[f[0]])
        if n.length < 1e-12:
            continue
        n.normalize()
        q, sn, _, _ = skin.find_nearest(c)
        if q is None or n.dot(sn) > 0:                       # an outer face
            continue
        h = tree.ray_cast(c - n * 1e-5, -n, 0.02)
        if h[0] is not None and (-n).dot(h[1]) > 0:
            out[k] = h[3]
    return out


def fix(coat_obj, suit_objs, body, report, leave=(), rounds=30):
    """Moves the coat out until every suit vertex under it sits CLEAR inside its inner face. Each round: the needs
    (poke(), less any whose suit place names one of `leave`), an envelope over the coat (per vertex, the strongest
    gaussian-weighted need within 3 SIGMA, as the Hello Owlie jacket's lift), then that envelope blurred over space
    (BLUR) so neighbouring vertices, both walls and the buttons on them move alike. Moves only add up outward."""
    me = coat_obj.data
    polys = [tuple(p.vertices) for p in me.polygons]
    R0 = np.array([tuple(v.co) for v in me.vertices])
    bV, bT = mesh_now(body)
    skin = BVHTree.FromPolygons(bV, bT, all_triangles=True)
    gaps0 = wall_gaps([Vector(r) for r in R0], polys, skin)
    suit = {}
    for o in suit_objs:
        V, T = mesh_now(o)
        reg = vertex_regions(o)
        suit[o.name] = (V, T, [suit_place(o.name, V[i], reg[i]) for i in range(len(V))])
    BLUR = SIGMA / 2
    kd_c = KDTree(len(R0))
    for i, r in enumerate(R0):
        kd_c.insert(r, i)
    kd_c.balance()
    nbr = []
    for r in R0:
        hits = kd_c.find_range(r, 3 * BLUR)
        idx = np.array([h[1] for h in hits])
        w = np.exp(-(np.array([h[2] for h in hits]) / BLUR) ** 2)
        nbr.append((idx, w / w.sum()))
    log, left = [], {}
    for rnd in range(rounds):
        cV, cT = mesh_now(coat_obj)
        res, needs = poke(cV, cT, bV, bT, suit, clear=CLEAR)
        kept = []
        for n in needs:
            if n[2] <= 0.3 * MM:                            # [mine]: below this a round is not worth it
                continue
            if any(word in n[3] for word in leave):
                left[n[3]] = max(left.get(n[3], 0.0), round(n[2] / MM, 1))
                continue
            kept.append(n)
        log.append(dict(round=rnd, poking=sum(len(r) for r in res.values()), needs=len(kept),
                        largest_need_mm=round(max((n[2] for n in kept), default=0) / MM, 2)))
        if not kept:
            break
        kd = KDTree(len(kept))
        for k, n in enumerate(kept):
            kd.insert(n[0], k)
        kd.balance()
        env = np.zeros((len(cV), 3))
        for i, p in enumerate(cV):
            bw = 0.0
            for _, k, dist in kd.find_range(p, 3 * SIGMA):
                g = math.exp(-(dist / SIGMA) ** 2) * kept[k][2]
                if g > bw:
                    bw, env[i] = g, tuple(kept[k][1] * g)
        inc = np.array([w @ env[idx] for idx, w in nbr])     # the blur lowers a peak: the next round tops it up
        co = np.array([tuple(v.co) for v in me.vertices]) + inc
        me.vertices.foreach_set("co", co.ravel())
        me.update()
        log[-1]["vertices_moved_over_0_1mm"] = int((np.linalg.norm(inc, axis=1) > 0.1 * MM).sum())
    D = np.array([tuple(v.co) for v in me.vertices]) - R0
    mag = np.linalg.norm(D, axis=1)
    k = int(mag.argmax())
    E = np.array([tuple(e.vertices) for e in me.edges])
    L = np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1)
    grad = np.linalg.norm(D[E[:, 0]] - D[E[:, 1]], axis=1) / np.maximum(L, 1e-4)        # m per m
    places = {}
    for i in np.nonzero(mag > 0.5 * MM)[0]:
        pl = coat_place(Vector(R0[i]))
        places[pl] = max(places.get(pl, 0.0), round(float(mag[i]) / MM, 1))
    comp_, size_ = islands(polys, len(R0))
    small_parts = [[i for i in range(len(R0)) if comp_[i] == c] for c, n in size_.items() if n < 100]
    gaps1 = wall_gaps([Vector(tuple(r)) for r in R0 + D], polys, skin)
    dg = sorted(((abs(gaps1[f] - g), f) for f, g in gaps0.items() if f in gaps1), reverse=True)
    lost = [f for f in gaps0 if f not in gaps1]
    dgv = np.array([d for d, _ in dg]) if dg else np.zeros(1)
    gap_places = {}
    for d_, f in dg:
        if d_ < 1 * MM:
            break
        pl = coat_place(sum((Vector(R0[i]) for i in polys[f]), Vector()) / len(polys[f]))
        e = gap_places.setdefault(pl, [0, 0.0])
        e[0] += 1
        e[1] = max(e[1], round(d_ / MM, 1))
    big = [f for f in polys if size_[comp_[f[0]]] >= 100]
    button_gap = {}
    for when, P in (("before", R0), ("after", R0 + D)):
        Vv = [Vector(tuple(r)) for r in P]
        t = BVHTree.FromPolygons(Vv, big)
        button_gap[when] = max(min(t.find_nearest(Vv[i])[3] for i in idx) for idx in small_parts) / MM
    report["fix"] = dict(rounds=log, clear_mm=CLEAR / MM, sigma_mm=SIGMA / MM, blur_mm=BLUR / MM,
                         left_unfixed=dict(words=list(leave), largest_need_mm_by_place=left),
                         vertices_moved_over_0_1mm=int((mag > 0.1 * MM).sum()),
                         vertices_moved_over_1mm=int((mag > 1 * MM).sum()),
                         largest_mm=round(float(mag[k]) / MM, 1), largest_at=cell(Vector(R0[k])),
                         largest_place=coat_place(Vector(R0[k])),
                         largest_by_place=dict(sorted(places.items(), key=lambda e: -e[1])),
                         steepest_move_change_mm_per_cm=round(float(grad.max()) * 10, 2),
                         buttons_and_ornaments=dict(parts=len(small_parts),
                                                    farthest_off_the_coat_mm={k: round(v, 2) for k, v in button_gap.items()}),
                         move_change_p99_mm_per_cm=round(float(np.percentile(grad, 99)) * 10, 2),
                         wall_gap=dict(inner_faces_with_outer_behind=len(gaps0),
                                       gap_before_mm_median=round(float(np.median(list(gaps0.values()))) / MM, 2),
                                       change_max_mm=round(float(dgv.max()) / MM, 2),
                                       change_p95_mm=round(float(np.percentile(dgv, 95)) / MM, 2),
                                       change_p99_mm=round(float(np.percentile(dgv, 99)) / MM, 2),
                                       faces_changed_over_1mm_by_place=gap_places,
                                       worst_at=cell(sum((Vector(R0[i]) for i in polys[dg[0][1]]), Vector()) / len(polys[dg[0][1]])) if dg else None,
                                       lost_outer_behind=len(lost)))
    return report["fix"]


# ---- stage 2: wider sleeves ------------------------------------------------------------------------------------
ELBOW_BLEND = 30 * MM
STATION = 10 * MM
F_SIGMA = 20 * MM
ARMHOLE = 40 * MM
B_FULL = 0.9
BUTTON = 25 * MM
TORSO_FIT = "ref_HQM_Coat_torso_fit"
SLEEVE_STATIONS = (0.08, 0.20, 0.30, 0.42, 0.55)
ARM_GROUPS = ("Shoulder_{s}", "Shoulder_{s}_Twist_01", "Shoulder_{s}_Twist_02", "Elbow_{s}", "Elbow_Twist_{s}",
              "Wrist_{s}", "ThumbFinger1_{s}", "ThumbFinger2_{s}", "RingFinger0_{s}", "PinkyFinger0_{s}")


def arm_bones(rig, side):
    return [np.array(rig.matrix_world @ rig.data.bones[f"{n}_{side}"].head_local) for n in ("Shoulder", "Elbow", "Wrist")]


def arm_axis(P, bones, blend=None):
    """The arm's own axis at rest: the upper-arm bone line (shoulder joint to elbow) and the forearm line (elbow to
    wrist), blended across the elbow's bisecting plane over +-blend. For points P (n, 3): the foot on the axis, the
    arc length s from the shoulder joint, the axis direction."""
    blend = ELBOW_BLEND if blend is None else blend
    Sh, El, Wr = bones
    d1 = El - Sh
    L1 = np.linalg.norm(d1)
    d1 = d1 / L1
    d2 = (Wr - El) / np.linalg.norm(Wr - El)
    t1, t2 = (P - Sh) @ d1, (P - El) @ d2
    nb = (d1 + d2) / np.linalg.norm(d1 + d2)
    x = np.clip(((P - El) @ nb + blend) / (2 * blend), 0, 1)
    w = x * x * (3 - 2 * x)
    foot = (1 - w)[:, None] * (Sh + t1[:, None] * d1) + w[:, None] * (El + t2[:, None] * d2)
    d = (1 - w)[:, None] * d1 + w[:, None] * d2
    return foot, (1 - w) * t1 + w * (L1 + t2), d / np.linalg.norm(d, axis=1)[:, None]


def arm_weight(o, side):
    """Per vertex, the summed weight of that side's arm bones (upper arm, its twists, forearm, hand)."""
    want = {g.format(s=side) for g in ARM_GROUPS}
    idx = {g.index for g in o.vertex_groups if g.name in want}
    out = np.zeros(len(o.data.vertices))
    for v in o.data.vertices:
        out[v.index] = sum(g.weight for g in v.groups if g.group in idx)
    return out


def cloth_distance(P, polys, seeds):
    """Per vertex, the shortest path along the cloth (mesh edges; vertices at one place, split for UVs, joined) to a
    seed vertex."""
    import heapq
    key = {}
    rep = np.array([key.setdefault((round(p[0], 5), round(p[1], 5), round(p[2], 5)), i) for i, p in enumerate(P)])
    nbr = {}
    for f in polys:
        for a, b in zip(f, f[1:] + f[:1]):
            a, b = int(rep[a]), int(rep[b])
            if a != b:
                L = float(np.linalg.norm(P[a] - P[b]))
                nbr.setdefault(a, []).append((b, L))
                nbr.setdefault(b, []).append((a, L))
    dist = np.full(len(P), np.inf)
    heap = []
    for i in np.nonzero(seeds)[0]:
        r = int(rep[i])
        if dist[r] > 0:
            dist[r] = 0.0
            heap.append((0.0, r))
    heapq.heapify(heap)
    while heap:
        d, a = heapq.heappop(heap)
        if d > dist[a]:
            continue
        for b, L in nbr.get(a, ()):
            if d + L < dist[b]:
                dist[b] = d + L
                heapq.heappush(heap, (d + L, b))
    return dist[rep]


def smooth_up(raw, st, sigma):
    """A smooth curve at or above raw (per station): a running maximum over +-sigma, then a gaussian of sigma."""
    h = int(round(sigma / (st[1] - st[0])))
    mx = np.array([raw[max(0, k - h):k + h + 1].max() for k in range(len(raw))])
    g = int(round(3 * sigma / (st[1] - st[0])))
    ker = np.exp(-(np.arange(-g, g + 1) * (st[1] - st[0]) / sigma) ** 2)
    ker /= ker.sum()
    return np.maximum(np.convolve(np.pad(mx, g, mode="edge"), ker, "valid"), 1.0)


def sleeve_needs(P, polys, big, wc, B, Q, ws, bones, gap):
    """For each shirt-sleeve vertex: the factor its station's radial scale must reach so the coat's innermost face, in
    the vertex's own direction from the arm's axis, sits `gap` outside it. Returns rows (s, factor needed, place) and
    the residue: vertices whose direction meets a sleeve face still inside the armhole blend (B < B_FULL), left to the
    report: dividing by a small B there took the factor along the whole upper arm to 1.5 (139 mm against the shirt's
    110; dry run 2026-12-10)."""
    foot, s, _ = arm_axis(P, bones)
    rc = np.linalg.norm(P - foot, axis=1)
    faces = [f for f in polys if all(big[i] and wc[i] >= 0.5 and rc[i] > 0.02 for i in f)]
    tree = BVHTree.FromPolygons([Vector(p) for p in P], faces)
    fq, sq, _ = arm_axis(Q, bones)
    rows, residue = [], []
    for i in np.nonzero(ws > 0.5)[0]:
        rv = Q[i] - fq[i]
        r = float(np.linalg.norm(rv))
        h = tree.ray_cast(Vector(fq[i]), Vector(rv / r), 0.25)
        if h[0] is None:
            continue
        k = (r + gap) / h[3]
        b = float(np.mean([B[j] for j in faces[h[2]]]))
        if k <= 1.0:
            continue
        if b < B_FULL:
            residue.append((float(sq[i]), k, b))
            continue
        rows.append((float(sq[i]), 1 + (k - 1) / b))
    return rows, residue


def widen_sleeves(coat_obj, shirt, rig, report, dry=False, rounds=3):
    """Each sleeve, cuff and cuff buttons included, wider by a radial scale about the arm's own axis (arm_axis()): one
    factor per station along the arm, the same for both arms (mirror-equal), from measurement (sleeve_needs(): the
    shirt sleeve's outer radius + CLEAR over the coat's inner radius, in each direction), smoothed up (smooth_up()).
    Across the armhole it fades to 1 over ARMHOLE along the cloth from Larian's own torso/arm weight split (cloth
    distance from the vertices weighted under half to that arm), so the torso, the shoulder seam and the armpit stay
    as stage 1 left them. Both walls at one place scale alike; the buttons and other small parts move rigidly with the
    cloth under them."""
    me = coat_obj.data
    polys = [tuple(p.vertices) for p in me.polygons]
    P0 = np.array([tuple(v.co) for v in me.vertices])
    comp, size = islands(polys, len(P0))
    ext = {}
    for i, c in enumerate(comp):
        e = ext.setdefault(c, [P0[i], P0[i]])
        ext[c] = [np.minimum(e[0], P0[i]), np.maximum(e[1], P0[i])]
    big = np.array([float((ext[c][1] - ext[c][0]).max()) >= BUTTON for c in comp])   # cloth, scaled
    Q = np.array([tuple(v.co) for v in shirt.data.vertices])
    st = np.arange(-0.05, 0.65, STATION)
    side_data, raw = {}, np.ones(len(st))
    for side in "LR":
        bones = arm_bones(rig, side)
        wc, ws = arm_weight(coat_obj, side), arm_weight(shirt, side)
        g = cloth_distance(P0, polys, wc < 0.5)
        x = np.clip(g / ARMHOLE, 0, 1)
        B = np.where(wc >= 0.5, x * x * (3 - 2 * x), 0.0)
        rows, residue = sleeve_needs(P0, polys, big, wc, B, Q, ws, bones, CLEAR)
        r_side = np.ones(len(st))
        for sv, k in rows:
            j = int(np.clip(round((sv - st[0]) / STATION), 0, len(st) - 1))
            r_side[j] = max(r_side[j], k)
        side_data[side] = dict(bones=bones, wc=wc, ws=ws, B=B, g=g, raw=r_side, residue=residue)
        raw = np.maximum(raw, r_side)
    f = smooth_up(raw, st, F_SIGMA)
    log = []
    for rnd in range(rounds):
        P = P0.copy()
        for side, sd in side_data.items():
            foot, s, _ = arm_axis(P0, sd["bones"])
            m = 1 + (np.interp(s, st, f) - 1) * sd["B"]
            sel = big & (sd["B"] > 0)
            P[sel] = foot[sel] + m[sel, None] * (P0[sel] - foot[sel])
        small_idx = np.nonzero(~big)[0]                     # rigid: the move of the nearest cloth vertex
        kd = KDTree(int(big.sum()))
        bi = np.nonzero(big)[0]
        for j, i in enumerate(bi):
            kd.insert(P0[i], j)
        kd.balance()
        for c in {comp[i] for i in small_idx}:
            idx = [i for i in small_idx if comp[i] == c]
            cen = P0[idx].mean(0)
            near = bi[kd.find(cen)[1]]
            P[idx] = P0[idx] + (P[near] - P0[near])
        worst = 1.0
        for side, sd in side_data.items():
            rows, _ = sleeve_needs(P, polys, big, sd["wc"], sd["B"], Q, sd["ws"], sd["bones"], CLEAR)
            for sv, k in rows:                               # k here: still needed on top of the factor applied
                if k > 1.0005:
                    j = int(np.clip(round((sv - st[0]) / STATION), 0, len(st) - 1))
                    raw[j] = max(raw[j], f[j] * k)
                    worst = max(worst, k)
        log.append(dict(round=rnd, still_short_factor=round(worst, 4)))
        if worst <= 1.0005:
            break
        f = smooth_up(raw, st, F_SIGMA)
    D = np.linalg.norm(P - P0, axis=1)
    k = int(D.argmax())
    out = dict(factor_by_station={f"{round(sv * 100):d} cm": round(float(fv), 3) for sv, fv in zip(st, f)
                                  if -0.001 < sv < 0.60 and round(sv * 100) % 2 == 0},
               measured_need_by_station={side: {f"{round(sv * 100):d} cm": round(float(r), 3) for sv, r in zip(st, sd["raw"]) if r > 1}
                                         for side, sd in side_data.items()},
               rounds=log, armhole_blend_mm=ARMHOLE / MM, station_mm=STATION / MM, smoothing_sigma_mm=F_SIGMA / MM,
               elbow_blend_mm=ELBOW_BLEND / MM, gap_mm=CLEAR / MM,
               larian_weight_band_mm={side: round(float(sd["g"][(sd["wc"] >= 0.5) & (sd["wc"] < 0.95)].max()) / MM, 1)
                                      for side, sd in side_data.items()},
               steepest_move_change_mm_per_cm=steepest(P0, P, polys),
               largest_move_mm=round(float(D[k]) / MM, 1), largest_at=cell(Vector(P0[k])),
               residue_in_armhole_blend={side: dict(vertices=len(sd["residue"]),
                                                    largest_factor_short=round(max((r[1] for r in sd["residue"]), default=1.0), 3),
                                                    at_s_cm=[round(min((r[0] for r in sd["residue"]), default=0) * 100, 1),
                                                             round(max((r[0] for r in sd["residue"]), default=0) * 100, 1)])
                                         for side, sd in side_data.items()})
    out["radius"] = sleeve_radii(P0, P, Q, side_data, big)
    out["mirror"] = dict(before=mirror_gap(P0, polys, side_data, big), after=mirror_gap(P, polys, side_data, big))
    out["shirt_cuff_showing"] = cuff_showing(P, Q, side_data, big)
    if not dry:
        me.vertices.foreach_set("co", P.ravel())
        me.update()
    report["sleeves"] = out
    return out


def steepest(P0, P, polys):
    """The largest change of the move between the two ends of one edge, per cm of the edge (mm/cm), and the 99th
    percentile."""
    E = {(min(a, b), max(a, b)) for f in polys for a, b in zip(f, f[1:] + f[:1])}
    E = np.array(sorted(E))
    D = P - P0
    L = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1)
    g = np.linalg.norm(D[E[:, 0]] - D[E[:, 1]], axis=1) / np.maximum(L, 1e-4) * 10
    return dict(max=round(float(g.max()), 2), p99=round(float(np.percentile(g, 99)), 2))


def sleeve_radii(P0, P, Q, side_data, big):
    """At SLEEVE_STATIONS (m from the shoulder joint along the arm's axis), +-1 cm: the coat sleeve's median and
    largest distance from the axis before and after, and the shirt sleeve's largest."""
    out = {}
    for side, sd in side_data.items():
        rows = {}
        for when, X in (("before", P0), ("after", P)):
            foot, s, _ = arm_axis(X, sd["bones"])
            r = np.linalg.norm(X - foot, axis=1)
            for s0 in SLEEVE_STATIONS:
                sel = big & (sd["wc"] >= 0.5) & (abs(s - s0) < 0.01) & (r > 0.02)
                e = rows.setdefault(f"{round(s0 * 100)} cm", {})
                e[f"coat_{when}_median_mm"] = round(float(np.median(r[sel])) / MM, 1) if sel.any() else None
                e[f"coat_{when}_max_mm"] = round(float(r[sel].max()) / MM, 1) if sel.any() else None
        fq, sq, _ = arm_axis(Q, sd["bones"])
        rq = np.linalg.norm(Q - fq, axis=1)
        for s0 in SLEEVE_STATIONS:
            sel = (sd["ws"] > 0.5) & (abs(sq - s0) < 0.01)
            rows[f"{round(s0 * 100)} cm"]["shirt_max_mm"] = round(float(rq[sel].max()) / MM, 1) if sel.any() else None
        out[side] = rows
    return out


def mirror_gap(P, polys, side_data, big):
    """His left sleeve mirrored across x = 0, against his right sleeve's surface: distance from each mirrored vertex to
    the nearest point of the right sleeve (mm)."""
    wl, wr = side_data["L"]["wc"], side_data["R"]["wc"]
    faces = [f for f in polys if all(big[i] and wr[i] >= 0.5 for i in f)]
    tree = BVHTree.FromPolygons([Vector(p) for p in P], faces)
    d = np.array([tree.find_nearest(Vector((-P[i, 0], P[i, 1], P[i, 2])))[3] for i in np.nonzero(big & (wl >= 0.5))[0]])
    return dict(vertices=len(d), max_mm=round(float(d.max()) / MM, 2), p95_mm=round(float(np.percentile(d, 95)) / MM, 2),
                median_mm=round(float(np.median(d)) / MM, 2))


def cuff_showing(P, Q, side_data, big):
    """How much of the shirt's cuff shows past the coat's cuff edge: along the arm's axis, from the coat sleeve's end
    to the shirt sleeve's end; and how far the shirt there stands out from the axis, against the cuff edge's own."""
    out = {}
    for side, sd in side_data.items():
        foot, s, _ = arm_axis(P, sd["bones"])
        r = np.linalg.norm(P - foot, axis=1)
        sel = big & (sd["wc"] >= 0.5)
        s_end = float(np.percentile(s[sel], 99.5))
        edge = sel & (s > s_end - 0.01)
        fq, sq, _ = arm_axis(Q, sd["bones"])
        rq = np.linalg.norm(Q - fq, axis=1)
        past = (sd["ws"] > 0.5) & (sq > s_end)
        out[side] = dict(coat_cuff_edge_s_cm=round(s_end * 100, 1),
                         shirt_past_the_cuff_edge_mm=round(float(sq[past].max() - s_end) / MM, 1) if past.any() else 0.0,
                         shirt_past_radius_max_mm=round(float(rq[past].max()) / MM, 1) if past.any() else None,
                         cuff_edge_radius_median_mm=round(float(np.median(r[edge])) / MM, 1),
                         cuff_edge_radius_max_mm=round(float(r[edge].max()) / MM, 1))
    return out


def step_sleeves(rig, body, suit_objs, report, opt, args, t0):
    global ARMHOLE
    ARMHOLE = float(opt.get("armhole", ARMHOLE / MM)) * MM
    out = Path(opt.get("json", ROOT / "projects/harlequin/review/bt2/coat-r2/coat-fit.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    coat = bpy.data.objects[COAT]
    shirt = bpy.data.objects["HQM_Shirt"]
    keep = bpy.data.objects.get(TORSO_FIT)                  # the coat as stage 1 left it: every re-run starts there
    if keep is None:
        keep = coat.copy()
        keep.data = coat.data.copy()
        keep.name = keep.data.name = TORSO_FIT
        keep.hide_render = True
        bpy.data.collections[REF_COLL].objects.link(keep)
        print("KEPT stage 1 coat as", TORSO_FIT)
    else:
        coat.data.vertices.foreach_set("co", np.array([tuple(v.co) for v in keep.data.vertices]).ravel())
        coat.data.update()
        print("RESTORED stage 1 coat from", TORSO_FIT)
    vis_tris = visible_body(body)
    vis = (vis_tris, body_edges(body, vis_tris))
    polys = [tuple(p.vertices) for p in coat.data.polygons]
    bV, bT = mesh_now(body)
    skin = BVHTree.FromPolygons(bV, bT, all_triangles=True)
    P_before = [v.co.copy() for v in coat.data.vertices]
    gaps0 = wall_gaps(P_before, polys, skin)
    if "--measure-before" in args:
        report["rest_before_sleeves"] = measure(coat, suit_objs, body, vis=vis)
    res = widen_sleeves(coat, shirt, rig, report, dry="--dry" in args)
    print("OUT sleeves:", json.dumps(res, indent=1))
    if "--dry" not in args:
        P_after = [v.co.copy() for v in coat.data.vertices]
        gaps1 = wall_gaps(P_after, polys, skin)
        report["sleeves"]["wall_gap"] = wall_change(gaps0, gaps1, polys, P_before)
        report["rest_after_sleeves"] = measure(coat, suit_objs, body, vis=vis)
        print("OUT rest, after the sleeves:", json.dumps(report["rest_after_sleeves"], indent=1))
        print("OUT wall gap:", json.dumps(report["sleeves"]["wall_gap"], indent=1))
    report["seconds"] = round(time.time() - t0, 1)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("WROTE", out)
    if "--save" in args and "--dry" not in args:
        bpy.ops.wm.save_mainfile()
        print("SAVED after sleeves")


def wall_change(gaps0, gaps1, polys, P0):
    """How the spacing between the two walls changed, per inner face that has an outer wall behind it (mm), and where:
    in proportion is the brief (a radial scale of f takes a 5 mm spacing to 5 f)."""
    rows = []
    for fidx, g in gaps0.items():
        if fidx in gaps1:
            c = sum((P0[i] for i in polys[fidx]), Vector()) / len(polys[fidx])
            rows.append((gaps1[fidx] - g, gaps1[fidx] / max(g, 1e-6), coat_place(c), fidx))
    d = np.array([abs(r[0]) for r in rows])
    by = {}
    for dv, ratio, pl, _ in rows:
        if abs(dv) >= 1 * MM:
            e = by.setdefault(pl, [0, 0.0, 0.0])
            e[0] += 1
            e[1] = max(e[1], round(dv / MM, 1))
            e[2] = max(e[2], round(ratio, 2))
    return dict(faces=len(rows), lost=len([f for f in gaps0 if f not in gaps1]),
                change_max_mm=round(float(d.max()) / MM, 2), change_p95_mm=round(float(np.percentile(d, 95)) / MM, 2),
                change_p99_mm=round(float(np.percentile(d, 99)) / MM, 2),
                over_1mm_by_place_count_maxmm_maxratio=by)


# ---- stage 3: his left front edge mirrored to his right --------------------------------------------------------------
SLEEVES_FIT = "ref_HQM_Coat_sleeves_fit"
FRONT_Z = (1.40, 1.70)
FRONT_ZSIG = 10 * MM
FRONT_FADE = 220 * MM
T_SMOOTH = 25 * MM


def front_edges(P, polys, big, zs):
    """Per height: the innermost |x| of the coat's front on each side, from rays straight back from the front at every
    0.5 mm of x (the first x whose ray meets the coat's cloth, not a button, in front of y 0.03)."""
    tree = BVHTree.FromPolygons([Vector(tuple(p)) for p in P], [f for f in polys if big[f[0]]])
    out = {}
    for side, sx in (("L", 1), ("R", -1)):
        e = np.full(len(zs), np.nan)
        for k, z in enumerate(zs):
            for x in np.arange(0, 0.16, 0.0005):
                h = tree.ray_cast(Vector((sx * x, 0.5, z)), Vector((0, -1, 0)), 0.5)
                if h[0] is not None and h[0].y > 0.03:
                    e[k] = x
                    break
        out[side] = e
    return out


def jabot_extent(zs):
    cr = bpy.data.objects["HQM_Cravat"]
    reg = [d.value for d in cr.data.attributes["HQM_Region"].data]
    vs = sorted({i for f, r in zip(cr.data.polygons, reg) if r == 41 for i in f.vertices})
    J = np.array([tuple(cr.data.vertices[i].co) for i in vs])
    L, R = np.full(len(zs), np.nan), np.full(len(zs), np.nan)
    for k, z in enumerate(zs):
        s = np.abs(J[:, 2] - z) < 0.0025
        if s.any():
            L[k], R[k] = J[s, 0].max(), -J[s, 0].min()
    return dict(L=L, R=R)


def widen_left_front(coat_obj, report, dry=False, rounds=3):
    """His left front edge and collar point moved out along the coat's own surface until, at each height, it stands as
    far from the centre as his right edge does (front_edges()). The move at the edge, m(z), is measured per 2.5 mm of
    height, smoothed up (running max over +-FRONT_ZSIG, then a gaussian of FRONT_ZSIG) and faded across the front over
    FRONT_FADE of cloth from the edge (smoothstep). Direction: the coat's horizontal surface tangent at the vertex,
    pointing round the body away from the centre front, so the cloth slides along itself and both walls (and the
    facing between them) move alike. Buttons and other parts under BUTTON across move rigidly with the cloth under
    them. Only his left (x > 0) moves; his right is the target."""
    me = coat_obj.data
    polys = [tuple(p.vertices) for p in me.polygons]
    P0 = np.array([tuple(v.co) for v in me.vertices])
    comp, size = islands(polys, len(P0))
    ext = {}
    for i, c in enumerate(comp):
        e = ext.setdefault(c, [P0[i], P0[i]])
        ext[c] = [np.minimum(e[0], P0[i]), np.maximum(e[1], P0[i])]
    big = np.array([float((ext[c][1] - ext[c][0]).max()) >= BUTTON for c in comp])
    zs = np.arange(FRONT_Z[0], FRONT_Z[1] + 1e-6, 0.0025)
    E0 = front_edges(P0, polys, big, zs)
    # the horizontal tangent round the body, from the face normals within 15 mm turned outward (inner walls too) and
    # without the rim faces of the front edge (normals along the move: they turned the edge's own vertices forward
    # or back, first dry run): t is horizontal, across the averaged normal, pointing round from the centre front
    FC = np.array([P0[list(f)].mean(0) for f in polys])
    FN = np.array([tuple(f.normal) for f in me.polygons])
    fbig = np.array([big[f[0]] for f in polys])
    kd = KDTree(len(FC))
    for i, q in enumerate(FC):
        kd.insert(q, i)
    kd.balance()
    T = np.zeros_like(P0)
    for i, q in enumerate(P0):
        if q[0] <= 0 or not (FRONT_Z[0] - 0.08 < q[2] < FRONT_Z[1] + 0.08):
            continue
        e_r = np.array([q[0], q[1] - (-0.006), 0.0])
        e_r /= np.linalg.norm(e_r)
        e_az = np.array([e_r[1], -e_r[0], 0.0])                 # round the body from the front toward his left
        idx = [h[1] for h in kd.find_range(q, 0.015) if fbig[h[1]]]
        n = FN[idx]
        n = n[np.abs(n @ e_az) < 0.6]
        if len(n):
            n = (n * np.sign(n @ e_r + 1e-9)[:, None]).sum(0)
            t = np.array([-n[1], n[0], 0.0])
        else:
            t = e_az.copy()
        if np.linalg.norm(t) < 1e-6:
            t = e_az.copy()
        t /= np.linalg.norm(t)
        T[i] = t if t @ e_az >= 0 else -t
    # one direction per place: averaged over T_SMOOTH [mine], so the two walls, the facing and the collar's layers at
    # one place slide alike (the per-vertex tangent parted the collar point's layers by up to 50 mm, second dry run)
    kv = KDTree(len(P0))
    for i, q in enumerate(P0):
        kv.insert(q, i)
    kv.balance()
    Ts = np.zeros_like(T)
    for i in np.nonzero(np.linalg.norm(T, axis=1) > 0)[0]:
        idx = [h[1] for h in kv.find_range(P0[i], T_SMOOTH)]
        t = T[idx].sum(0)
        Ts[i] = t / max(np.linalg.norm(t), 1e-9)
    T = Ts
    need = np.nan_to_num(E0["R"] - E0["L"], nan=0.0).clip(0)
    log, m = [], np.zeros(len(zs))
    P = P0.copy()
    for rnd in range(rounds):
        h = int(round(FRONT_ZSIG / 0.0025))
        mx = np.array([need[max(0, k - h):k + h + 1].max() for k in range(len(need))])
        g = 3 * h
        ker = np.exp(-(np.arange(-g, g + 1) * 0.0025 / FRONT_ZSIG) ** 2)
        ker /= ker.sum()
        m = np.convolve(np.pad(mx, g), ker, "valid")
        m_ext = np.convolve(np.pad(mx, 2 * g), ker, "valid")       # the same, carried g rows past each end to 0
        zs_ext = zs[0] + (np.arange(len(m_ext)) - g) * 0.0025
        edge = np.zeros(len(P0), bool)
        for k, z in enumerate(zs):
            if not np.isnan(E0["L"][k]):
                edge |= (np.abs(P0[:, 2] - z) < 0.00125) & (P0[:, 0] > 0) & (P0[:, 1] > 0.03) & \
                        (P0[:, 0] <= E0["L"][k] + 0.004) & big
        gd = cloth_distance(P0, polys, edge)
        w = np.clip(1 - gd / FRONT_FADE, 0, 1)
        w = w * w * (3 - 2 * w)
        mz = np.interp(P0[:, 2], zs_ext, m_ext, left=0, right=0)
        P = P0 + T * (mz * w)[:, None]
        small = np.nonzero(~big)[0]
        bi = np.nonzero(big)[0]
        kdb = KDTree(len(bi))
        for j, i in enumerate(bi):
            kdb.insert(P0[i], j)
        kdb.balance()
        for c in {comp[i] for i in small}:
            idx = [i for i in small if comp[i] == c]
            near = bi[kdb.find(P0[idx].mean(0))[1]]
            P[idx] = P0[idx] + (P[near] - P0[near])
        E1 = front_edges(P, polys, big, zs)
        short = np.nan_to_num(E1["R"] - E1["L"], nan=0.0)
        log.append(dict(round=rnd, edge_move_mm_max=round(float(m.max()) / MM, 1),
                        still_short_mm_max=round(float(short.max()) / MM, 2)))
        if short.max() <= 0.5 * MM:                               # [mine]
            break
        need = need + short.clip(0)
    D = np.linalg.norm(P - P0, axis=1)
    k = int(D.argmax())
    Eg = np.array([tuple(e.vertices) for e in me.edges])
    L0 = np.linalg.norm(P0[Eg[:, 0]] - P0[Eg[:, 1]], axis=1)
    L1 = np.linalg.norm(P[Eg[:, 0]] - P[Eg[:, 1]], axis=1)
    mv = (D[Eg[:, 0]] > 0.1 * MM) | (D[Eg[:, 1]] > 0.1 * MM)
    ratio = L1[mv] / np.maximum(L0[mv], 1e-7)
    worst_edges = []
    for j in np.argsort(-np.abs(np.log(np.maximum(L1, 1e-9) / np.maximum(L0, 1e-9))) * mv)[:12]:
        a_, b_ = Eg[j]
        worst_edges.append(dict(ratio=round(float(L1[j] / max(L0[j], 1e-9)), 2), length_mm=round(float(L0[j]) / MM, 1),
                                at=cell(Vector(P0[a_]), 0.005), moves_mm=[round(float(D[a_]) / MM, 1), round(float(D[b_]) / MM, 1)],
                                parts_big=[bool(big[a_]), bool(big[b_])]))
    J = jabot_extent(zs)
    rows = []
    for k2, z in enumerate(zs):
        if round(z * 1000) % 10 == 0 and not np.isnan(J["L"][k2]):
            rows.append(dict(z=round(float(z), 3),
                             his_left_edge_mm=dict(before=round(float(E0["L"][k2]) / MM, 1), after=round(float(E1["L"][k2]) / MM, 1)),
                             his_right_edge_mm=round(float(E0["R"][k2]) / MM, 1),
                             jabot_extent_mm=dict(his_left=round(float(J["L"][k2]) / MM, 1), his_right=round(float(J["R"][k2]) / MM, 1)),
                             clear_of_jabot_mm=dict(his_left_before=round(float(E0["L"][k2] - J["L"][k2]) / MM, 1),
                                                    his_left_after=round(float(E1["L"][k2] - J["L"][k2]) / MM, 1),
                                                    his_right=round(float(E0["R"][k2] - J["R"][k2]) / MM, 1))))
    out = dict(rounds=log, fade_mm=FRONT_FADE / MM, z_sigma_mm=FRONT_ZSIG / MM, z_range=FRONT_Z,
               vertices_moved_over_0_1mm=int((D > 0.1 * MM).sum()),
               largest_move_mm=round(float(D[k]) / MM, 1), largest_at=cell(Vector(P0[k])),
               edge_length_ratio=dict(min=round(float(ratio.min()), 3), p1=round(float(np.percentile(ratio, 1)), 3),
                                      p99=round(float(np.percentile(ratio, 99)), 3), max=round(float(ratio.max()), 3)),
               steepest_move_change_mm_per_cm=steepest(P0, P, polys), worst_edges=worst_edges, by_height=rows)
    if not dry:
        me.vertices.foreach_set("co", P.ravel())
        me.update()
    report["left_front"] = out
    return out


def keep_or_restore(coat, name):
    keep = bpy.data.objects.get(name)
    if keep is None:
        keep = coat.copy()
        keep.data = coat.data.copy()
        keep.name = keep.data.name = name
        keep.hide_render = True
        bpy.data.collections[REF_COLL].objects.link(keep)
        print("KEPT the coat as", name)
    else:
        coat.data.vertices.foreach_set("co", np.array([tuple(v.co) for v in keep.data.vertices]).ravel())
        coat.data.update()
        print("RESTORED the coat from", name)


def step_front(rig, body, suit_objs, report, opt, args, t0):
    global FRONT_FADE, FRONT_ZSIG
    FRONT_FADE = float(opt.get("fade", FRONT_FADE / MM)) * MM
    FRONT_ZSIG = float(opt.get("zsig", FRONT_ZSIG / MM)) * MM
    out = Path(opt.get("json", ROOT / "projects/harlequin/review/bt2/coat-r3/coat-front.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    coat = bpy.data.objects[COAT]
    keep_or_restore(coat, SLEEVES_FIT)                     # every re-run starts from the coat as stage 2 left it
    polys = [tuple(p.vertices) for p in coat.data.polygons]
    bV, bT = mesh_now(body)
    skin = BVHTree.FromPolygons(bV, bT, all_triangles=True)
    P_before = [v.co.copy() for v in coat.data.vertices]
    gaps0 = wall_gaps(P_before, polys, skin)
    res = widen_left_front(coat, report, dry="--dry" in args)
    print("OUT left front:", json.dumps({k: v for k, v in res.items() if k != "by_height"}, indent=1))
    for r in res["by_height"]:
        print("ROW", json.dumps(r))
    if "--dry" not in args:
        # then stage 1's outward field for what now pokes through (the moved front over the waistcoat's front and
        # shoulder, up to 6.3 mm; the raised waistcoat back neckline under the collar, 1.7 mm: first front run),
        # leaving the shirt's sleeves, cuffs and armpits to their own step
        fix(coat, suit_objs, body, report, leave=("shirt sleeve", "shirt cuff", "shirt armpit"))
        report["fix_after_front"] = report.pop("fix")
        print("OUT fix after the front:", json.dumps({k: report["fix_after_front"][k] for k in
              ("rounds", "largest_mm", "largest_at", "largest_by_place")}, indent=1))
        gaps1 = wall_gaps([v.co.copy() for v in coat.data.vertices], polys, skin)
        report["left_front"]["wall_gap"] = wall_change(gaps0, gaps1, polys, P_before)
        vis_tris = visible_body(body)
        report["rest_after_front"] = measure(coat, suit_objs, body, vis=(vis_tris, body_edges(body, vis_tris)))
        print("OUT wall gap:", json.dumps(report["left_front"]["wall_gap"], indent=1))
        print("OUT rest, after the front:", json.dumps(report["rest_after_front"], indent=1))
    report["seconds"] = round(time.time() - t0, 1)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("WROTE", out)
    if "--save" in args and "--dry" not in args:
        bpy.ops.wm.save_mainfile()
        print("SAVED after the left front")


# ---- stage 4: one smooth sleeve (the radius, not the factor) ---------------------------------------------------------
S_LO = 0.08                     # the profile is shaped from here to the cuff's top; above, the armhole fade (B) rules
PROF_ST = 0.005                 # profile stations every 5 mm
PROF_WIN = 0.02                 # each station's median over +-20 mm of arm
PROF_SIG = 0.015                # the final profile smoothed by a gaussian of 15 mm
CUFF_JOIN = 0.05                # the tube's offset joins the cuff's over 50 mm under the cuff's top (20 mm: the cuff's layers crossed)
CUFF_FLARE_R = 0.075            # Larian's turned-back cuff stands 83-108 mm off the axis, the forearm under 62 mm
DISC = 40                       # parts of fewer vertices than this are not cloth to clear (the sleeve-end disc)
INNER_R = 0.02                  # under this radius (the disc closing the sleeve inside the cuff) the offset scales in


def arm_sides(coat_obj, shirt, rig, P0, polys):
    side_data = {}
    for side in "LR":
        bones = arm_bones(rig, side)
        wc, ws = arm_weight(coat_obj, side), arm_weight(shirt, side)
        g = cloth_distance(P0, polys, wc < 0.5)
        x = np.clip(g / ARMHOLE, 0, 1)
        side_data[side] = dict(bones=bones, wc=wc, ws=ws, B=np.where(wc >= 0.5, x * x * (3 - 2 * x), 0.0), g=g)
    return side_data


def add_needs(P, polys, big, sd, Q, gap):
    """sleeve_needs() as an offset: per shirt-sleeve vertex (s, mm the coat's innermost face in its own direction from
    the axis must move out to stand `gap` outside it), where the armhole fade is full; and the residue inside it.
    `big` here leaves out Larian's 18-vertex disc that closes each sleeve inside the cuff (DISC): the shirt's hand end
    passes through it whatever the offset, and counting it took the cuff's offset from 37 to 142 mm (dry run)."""
    foot, s, _ = arm_axis(P, sd["bones"])
    rc = np.linalg.norm(P - foot, axis=1)
    faces = [f for f in polys if all(big[i] and sd["wc"][i] >= 0.5 and rc[i] > 0.02 for i in f)]
    tree = BVHTree.FromPolygons([Vector(p) for p in P], faces)
    fq, sq, _ = arm_axis(Q, sd["bones"])
    rows, residue = [], []
    for i in np.nonzero(sd["ws"] > 0.5)[0]:
        rv = Q[i] - fq[i]
        r = float(np.linalg.norm(rv))
        h = tree.ray_cast(Vector(fq[i]), Vector(rv / r), 0.25)
        if h[0] is None or r + gap <= h[3]:
            continue
        b = float(np.mean([sd["B"][j] for j in faces[h[2]]]))
        (rows if b >= B_FULL else residue).append((float(sq[i]), (r + gap - h[3]) / max(b, 1e-6)))
    return rows, residue


def radius_profile(P, big, side_data, st, win=PROF_WIN):
    """Per side and station: the median and 90th percentile of the sleeve cloth's distance from the arm's axis."""
    out = {}
    for side, sd in side_data.items():
        foot, s, _ = arm_axis(P, sd["bones"])
        r = np.linalg.norm(P - foot, axis=1)
        base = big & (sd["wc"] >= 0.5) & (r > INNER_R)
        med, p90 = np.full(len(st), np.nan), np.full(len(st), np.nan)
        for k, s0 in enumerate(st):
            sel = base & (np.abs(s - s0) <= win)
            if sel.sum() >= 4:
                med[k], p90[k] = np.median(r[sel]), np.percentile(r[sel], 90)
        out[side] = (med, p90)
    return out


def gauss(y, sigma, step):
    g = int(round(3 * sigma / step))
    ker = np.exp(-(np.arange(-g, g + 1) * step / sigma) ** 2)
    return np.convolve(np.pad(y, g, mode="edge"), ker / ker.sum(), "valid")


def smooth_sleeves(coat_obj, shirt, rig, report, dry=False, rounds=4, flat_cuff=True):
    """Both sleeves let out by an offset d(s) along the arm (every vertex r -> r + d(s) B from the arm's axis; inside
    INNER_R the offset scales in so the hidden disc keeps its centre), chosen so that the sleeve's own median radius
    from S_LO to the cuff's top is one smooth taper: never rising toward the wrist, never steeper than Larian's own
    sleeve, at or above the measured need everywhere (add_needs(): the shirt's poet sleeve + CLEAR in each direction).
    The turned-back cuff below its top is let out by its own measured need. An offset keeps both walls' spacing and
    Larian's cuff flare; stage 2's radial scale doubled them (the cuff's top edge stood 190-212 mm off the axis).
    The same curve on both arms; buttons move rigidly with the cloth under them."""
    me = coat_obj.data
    polys = [tuple(p.vertices) for p in me.polygons]
    P0 = np.array([tuple(v.co) for v in me.vertices])
    comp, size = islands(polys, len(P0))
    ext = {}
    for i, c in enumerate(comp):
        e = ext.setdefault(c, [P0[i], P0[i]])
        ext[c] = [np.minimum(e[0], P0[i]), np.maximum(e[1], P0[i])]
    big = np.array([float((ext[c][1] - ext[c][0]).max()) >= BUTTON for c in comp])
    cloth = big & np.array([size[c] >= DISC for c in comp])
    Q = np.array([tuple(v.co) for v in shirt.data.vertices])
    side_data = arm_sides(coat_obj, shirt, rig, P0, polys)
    st = np.arange(0.0, 0.62 + 1e-9, PROF_ST)
    # the cuff's top: the first place down the forearm where Larian's cuff flare stands out
    tops = []
    for side, sd in side_data.items():
        foot, s, _ = arm_axis(P0, sd["bones"])
        r = np.linalg.norm(P0 - foot, axis=1)
        sel = big & (sd["wc"] >= 0.5) & (s > 0.38) & (r > CUFF_FLARE_R)
        tops.append(float(s[sel].min()))
    s_c = min(tops)
    prof0 = radius_profile(P0, big, side_data, st)
    R0 = np.nanmax(np.stack([prof0[k][0] for k in "LR"]), axis=0)          # the larger arm, so both share one curve
    ok = ~np.isnan(R0)
    R0 = gauss(np.interp(st, st[ok], R0[ok]), PROF_SIG, PROF_ST)
    tube = (st >= S_LO) & (st <= s_c)
    slope = np.diff(R0[tube]) / PROF_ST                                     # m per m (negative: tapering)
    L = float(-slope.min())                                                 # Larian's steepest taper
    dn = np.zeros(len(st))
    for side, sd in side_data.items():
        for sv, need in add_needs(P0, polys, cloth, sd, Q, CLEAR)[0]:
            k = int(np.clip(round(sv / PROF_ST), 0, len(st) - 1))
            dn[k] = max(dn[k], need)
    log = []
    P = P0.copy()
    for rnd in range(rounds):
        resid = {}
        h = int(round(0.01 / PROF_ST))                                     # the need over +-10 mm of arm
        dnu = np.array([dn[max(0, k - h):k + h + 1].max() for k in range(len(dn))])
        # the tube: the smallest non-rising profile at or above Larian + need, its taper no steeper than L
        N = R0 + dnu
        T = N.copy()
        idx = np.nonzero(tube)[0]
        for k in idx[::-1][1:]:
            T[k] = max(T[k], T[k + 1])
        for k in idx[1:]:
            T[k] = max(T[k], T[k - 1] - L * PROF_ST)
        Tg = gauss(np.where(tube, T, np.nan_to_num(T)), PROF_SIG, PROF_ST)
        Tg[tube] += max(0.0, float((T[tube] - Tg[tube]).max()))             # lift, never below the need
        d = np.zeros(len(st))
        d[tube] = Tg[tube] - R0[tube]
        d[st < S_LO] = d[idx[0]]
        # the cuff: its own need, smoothed up, joined to the tube's end over CUFF_JOIN under the cuff's top
        cuff = st > s_c
        dc = gauss(np.array([dnu[max(0, k - 2 * h):k + 2 * h + 1].max() for k in range(len(dnu))]), 0.01, PROF_ST)
        dc = np.maximum(dc, dnu)
        j = np.clip((st - s_c) / CUFF_JOIN, 0, 1)
        j = j * j * (3 - 2 * j)
        d[cuff] = (1 - j[cuff]) * d[idx[-1]] + j[cuff] * np.maximum(dc[cuff], 0)
        d[cuff] = np.maximum(d[cuff], dnu[cuff])
        if flat_cuff:                                 # one offset for the whole turned-back cuff: its layers lie a few
            full = st >= s_c + CUFF_JOIN              # mm apart along the arm, so an offset that varies there shears
            d[full] = d[full].max()                   # one layer through the other
            d[cuff & ~full] = np.maximum(d[cuff & ~full], (1 - j[cuff & ~full]) * d[idx[-1]] + j[cuff & ~full] * d[full].max())
        d = np.maximum(d, 0)
        P = P0.copy()
        for side, sd in side_data.items():
            foot, s, _ = arm_axis(P0, sd["bones"])
            rv = P0 - foot
            r = np.linalg.norm(rv, axis=1)
            add = np.interp(s, st, d) * sd["B"]
            sel = big & (sd["B"] > 0)
            far = sel & (r >= INNER_R)
            near = sel & (r < INNER_R)
            P[far] = foot[far] + rv[far] * ((r[far] + add[far]) / r[far])[:, None]
            P[near] = foot[near] + rv[near] * (1 + add[near] / INNER_R)[:, None]
        # buttons: rigid, moved out by the offset at their own centre, along their own centre's direction from the
        # axis (the nearest cloth vertex's move points elsewhere on a cone: the cuff buttons sank into the cuff, 57
        # crossings a cuff, first run)
        small_idx = np.nonzero(~big)[0]
        bi = np.nonzero(big)[0]
        kd = KDTree(len(bi))
        for jj, i in enumerate(bi):
            kd.insert(P0[i], jj)
        kd.balance()
        for c in {comp[i] for i in small_idx}:
            ids = [i for i in small_idx if comp[i] == c]
            cen = P0[ids].mean(0)
            near_i = bi[kd.find(cen)[1]]
            moved = False
            for side, sd in side_data.items():
                if sd["wc"][near_i] >= 0.5 and sd["B"][near_i] > 0:
                    fc, sc, _ = arm_axis(cen[None], sd["bones"])
                    rv = cen - fc[0]
                    P[ids] = P0[ids] + rv / np.linalg.norm(rv) * float(np.interp(sc[0], st, d)) * sd["B"][near_i]
                    moved = True
            if not moved:
                P[ids] = P0[ids] + (P[near_i] - P0[near_i])
        short = 0.0
        for side, sd in side_data.items():
            rows, residue = add_needs(P, polys, cloth, sd, Q, CLEAR)
            resid[side] = residue
            for sv, need in rows:                     # still short: this round's offset there plus the shortfall
                k = int(np.clip(round(sv / PROF_ST), 0, len(st) - 1))
                dn[k] = max(dn[k], d[k] + need)
                short = max(short, need)
        worst_s = max(((sv, need) for sd in side_data.values() for sv, need in add_needs(P, polys, cloth, sd, Q, CLEAR)[0]),
                      key=lambda x: x[1], default=(0, 0))
        log.append(dict(round=rnd, still_short_mm=round(short / MM, 2), offset_max_mm=round(float(d.max()) / MM, 1),
                        worst_at_s_cm=round(worst_s[0] * 100, 1),
                        offset_40_50_mm=[round(float(v) / MM, 1) for v in d[(st >= 0.40) & (st <= 0.50)]]))
        if short <= 0.05 * MM:
            break
    D = np.linalg.norm(P - P0, axis=1)
    kmax = int(D.argmax())
    prof1 = radius_profile(P, big, side_data, st)
    out = dict(rounds=log, cuff_top_s_cm=round(s_c * 100, 1), taper_limit_mm_per_cm=round(L * 10, 2),
               offset_mm_by_station={f"{round(x * 100)} cm": round(float(v) / MM, 1) for x, v in zip(st, d)
                                     if round(x * 1000) % 20 == 0},
               largest_move_mm=round(float(D[kmax]) / MM, 1), largest_at=cell(Vector(P0[kmax])),
               steepest_move_change_mm_per_cm=steepest(P0, P, polys),
               residue_in_armhole_blend={side: dict(vertices=len(r_), largest_mm=round(max((x[1] for x in r_), default=0) / MM, 1))
                                         for side, r_ in resid.items()})
    out["profile"] = dict(stations_cm=[round(x * 100, 1) for x in st], larian=prof0, after=prof1)
    out["mirror"] = dict(before=mirror_gap(P0, polys, side_data, big), after=mirror_gap(P, polys, side_data, big))
    out["shirt_cuff_showing"] = cuff_showing(P, Q, side_data, big)
    if not dry:
        me.vertices.foreach_set("co", P.ravel())
        me.update()
    report["sleeves_smooth"] = out
    return out, side_data, big, st


def step_sleeves_smooth(rig, body, suit_objs, report, opt, args, t0):
    out = Path(opt.get("json", ROOT / "projects/harlequin/review/bt2/coat-r4/coat-sleeves.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    coat = bpy.data.objects[COAT]
    shirt = bpy.data.objects["HQM_Shirt"]
    stage2 = bpy.data.objects.get(SLEEVES_FIT)                # stage 2's sleeves, for the before/after table
    P2 = np.array([tuple(v.co) for v in stage2.data.vertices]) if stage2 else None
    keep = bpy.data.objects[TORSO_FIT]
    coat.data.vertices.foreach_set("co", np.array([tuple(v.co) for v in keep.data.vertices]).ravel())
    coat.data.update()
    print("RESTORED stage 1 coat from", TORSO_FIT)
    polys = [tuple(p.vertices) for p in coat.data.polygons]
    bV, bT = mesh_now(body)
    skin = BVHTree.FromPolygons(bV, bT, all_triangles=True)
    P_before = [v.co.copy() for v in coat.data.vertices]
    gaps0 = wall_gaps(P_before, polys, skin)
    res, side_data, big, st = smooth_sleeves(coat, shirt, rig, report, dry="--dry" in args)
    if P2 is not None:
        res["profile"]["stage2"] = radius_profile(P2, big, side_data, st)
    pr = res["profile"]
    table = {}
    for side in "LR":
        rows = {}
        for k, x in enumerate(st):
            if round(x * 1000) % 20 == 0 and 0.06 <= x <= 0.60:
                rows[f"{round(x * 100)} cm"] = {w: (round(float(pr[w][side][0][k]) / MM, 1) if not np.isnan(pr[w][side][0][k]) else None,
                                                    round(float(pr[w][side][1][k]) / MM, 1) if not np.isnan(pr[w][side][1][k]) else None)
                                                for w in ("larian", "stage2", "after") if w in pr}
        table[side] = rows
    res["radius_median_p90_mm"] = table
    for w in ("larian", "stage2", "after"):
        if w in pr:
            pr[w] = {side: [[None if np.isnan(v) else round(float(v) / MM, 1) for v in arr] for arr in pr[w][side]] for side in "LR"}
    # smoothness of the result, from S_LO to the cuff's top: the largest rise toward the wrist (mm per 5 mm station)
    def rise(w):
        r = {}
        for side in "LR":
            med = np.array([np.nan if v is None else v for v in pr[w][side][0]])
            sel = (st >= S_LO) & (st <= res["cuff_top_s_cm"] / 100)
            m = med[sel]
            dd = np.diff(m[~np.isnan(m)])
            r[side] = dict(largest_rise_mm=round(float(dd.max()), 2), steepest_fall_mm=round(float(-dd.min()), 2))
        return r
    res["tube_rise"] = {w: rise(w) for w in ("larian", "stage2", "after") if w in pr}
    print("OUT sleeves smooth:", json.dumps({k: v for k, v in res.items() if k not in ("profile",)}, indent=1))
    if "--dry" not in args:
        gaps1 = wall_gaps([v.co.copy() for v in coat.data.vertices], polys, skin)
        res["wall_gap"] = wall_change(gaps0, gaps1, polys, P_before)
        vis_tris = visible_body(body)
        report["rest_after_sleeves_smooth"] = measure(coat, suit_objs, body, vis=(vis_tris, body_edges(body, vis_tris)))
        if stage2 is not None:                                # the front step keeps the new sleeves on its next run
            bpy.data.objects.remove(stage2, do_unlink=True)
            print("REMOVED", SLEEVES_FIT, "(stage 2's sleeves): run --step=front next")
    report["seconds"] = round(time.time() - t0, 1)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("WROTE", out)
    if "--save" in args and "--dry" not in args:
        bpy.ops.wm.save_mainfile()
        print("SAVED after the smooth sleeves")



def main():
    global SIGMA, CLEAR
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
    SIGMA = float(opt.get("sigma", SIGMA / MM)) * MM
    CLEAR = float(opt.get("clear", CLEAR / MM)) * MM
    t0 = time.time()
    out = Path(opt.get("json", ROOT / "projects/harlequin/review/bt2/coat-r1/coat-fit.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    body = bpy.data.objects[BODY]
    suit_objs = [bpy.data.objects[n] for n in SUIT]
    report = dict(source=str(SRC.relative_to(ROOT)), clear_mm=CLEAR / MM, sigma_mm=SIGMA / MM, reach_mm=REACH / MM)
    if opt.get("step") == "sleeves":                        # stage 2, on the saved coat: no re-import
        return step_sleeves(rig, body, suit_objs, report, opt, args, t0)
    if opt.get("step") == "sleeves-smooth":                 # stage 4, from stage 1's coat; then --step=front again
        return step_sleeves_smooth(rig, body, suit_objs, report, opt, args, t0)
    if opt.get("step") == "front":                          # stage 3 B, on the saved coat
        return step_front(rig, body, suit_objs, report, opt, args, t0)
    coat, ref = import_coat(rig, report)
    bpy.context.view_layer.update()
    vis_tris = visible_body(body)
    vis = (vis_tris, body_edges(body, vis_tris))
    report["rest_larian"] = measure(coat, suit_objs, body, vis=vis)     # the coat is still Larian's here
    print("OUT rest, Larian's coat:", json.dumps(report["rest_larian"], indent=1))
    if "--save" in args:
        bpy.ops.wm.save_mainfile()
        print("SAVED after import")
    if "--no-fix" not in args:
        leave = tuple(w for w in opt.get("leave", ",".join(LEAVE)).split(",") if w)
        report["left_unfixed"] = list(leave)
        print("OUT fix:", json.dumps(fix(coat, suit_objs, body, report, leave=leave), indent=1))
        report["rest_after_fix"] = measure(coat, suit_objs, body, vis=vis)
        print("OUT rest, after the fix:", json.dumps(report["rest_after_fix"], indent=1))
    report["seconds"] = round(time.time() - t0, 1)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("WROTE", out)
    if "--save" in args:
        bpy.ops.wm.save_mainfile()
        print("SAVED" + ("" if "--no-fix" in args else " after fix"))


if __name__ == "__main__":
    main()
