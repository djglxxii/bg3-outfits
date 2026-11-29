"""Mosh Pit Wraps and Glove, stage 5: UVs for the item's one 2048 texture set (HUM_F, underwear slot,
projects/mosh-pit-wraps).

Plan 5.5 (2026-11-27): "one 2048 set [mine]. About 0.2 m2, so about 3,800 texels/m. Every piece is one-sided, so it's all
unique." Measured (2026-11-28) the item has 0.49 m2 of faces, about 0.29 m2 of them where they can be seen: each band
and strip has an inner face on the skin or on the layer under it, laid out here at a tenth of the density. Nothing is
mirrored: each piece is laid out whole.

Seams (references/uv-layout.md):
- Bands round a limb (the thigh tapes, both passes of the crossed wrap, the strap's band, the keeper, the wrap's level
  top turn, the bracer's rims): meshlib.limb_band's stadium swept round (ring_part: faces i-major, a section of P faces
  per angle). The inner face (the stadium's d = 0 rows, against the skin or the layer under it) is its own island in
  the hidden group; the outer face and both rounded edges are one strip. Each is cut across at the band's first
  section, where its create script put the hidden side (phi0: the tapes' and the crossed wrap's overlap at the rear
  inner thigh, the strap's under its keeper, the top turn's and the rims' on the arm's inner side). The keeper, which
  has no phi0, is cut at its section nearest the skin (under the band). Laid straight.
- The wound strips (the wrap's dark and ivory strips, the bracer's leather strip; meshlib.limb_wrap's strip_part):
  inner face apart as for the bands; the rest cut across once a turn, where the strip passes the arm's inner side (the
  side toward the body; the rise of the wrap's turns gathers there too). Laid straight. Their end caps (tucked under the
  top turn, the bracer and its rims) are the "end" group. The strap's tail is short: inner face apart, no cut.
- The glove: a back and a palm half, split where the surface turns from the back of the hand to the palm: each face's
  side of the plane through its nearest bone segment (the forearm, the metacarpals, each phalanx and the thumb's) square
  to the back of the hand, or for the thumb to its nail. So the seams run along the sides of the fingers and thumb, round
  each tip, along the hand's edges and up both sides of the forearm to the cuff, as a glove's fourchette seams do.
  The rolled lip apart from the shell, cut across on the ulnar side where the shell's seam meets the cuff, laid straight.
- Hardware: the buckle's frame and prong, the bracer's staple and ring smart-projected (metal); the bracer's four wire
  arcs, closed tubes with ball ends, slit along their underside (against the bracer).

Relative density per group [mine]: leather and cloth 1.0 (what shows); metal 0.8 (the top's); end caps 0.5; hidden
0.1 (the boots' footbed). 2048 with an 8 px margin (the Aerobics footwear's at 2048). Packed by outlines
(uvlib.pack_outlines), every island free to turn by quarter turns, so the straight strips stay square to the map.

The face attribute MP_UVGroup records each face's group (GROUPS order) for stage 6; MP_Region keeps the material
(plan 5.4). Only the UV map, the seams and that attribute change. Rerun after the create and skin scripts.

  blender.cmd --background reference/game/workbench/mosh-pit.blend --python-exit-code 1
      --python tools/uv_mosh_pit_wraps.py -- [--save] [--preview=<blend>] [--report=<json>] [--layout=<json>]
  blender.cmd ... --python tools/uv_mosh_pit_wraps.py -- --check [--report=<json>]   (the gate on the saved UVs)
  python tools/uv_mosh_pit_wraps.py --draw <layout.json> <png>     (the islands coloured by group)

--preview saves a copy of the laid-out scene (uv-layout.md: copy it over the workbench on approval).
"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

GROUPS = ["leather", "cloth", "metal", "end", "hidden"]
GROUP_COLOURS = {"leather": (70, 62, 62), "cloth": (215, 205, 185), "metal": (200, 170, 90), "end": (110, 150, 200),
                 "hidden": (90, 200, 120)}


def draw(layout_path, out):
    """The atlas: each laid-out face filled with its group's colour, outlined darker (scripts/uvdraw.py)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
    import uvdraw
    uvdraw.draw(layout_path, out, GROUP_COLOURS)


if "--draw" in sys.argv:
    i = sys.argv.index("--draw")
    draw(sys.argv[i + 1], sys.argv[i + 2])
    sys.exit(0)

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import uvlib as ul  # noqa: E402  (references/uv-layout.md)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
SIZE, MARGIN_PX = 2048, int(OPT.get("margin", 8))
DENSITY = dict(leather=1.0, cloth=1.0, metal=0.8, end=0.5, hidden=0.1)       # [mine]
SEAM_PEN = 30                                  # a seam path pays 1 + 30 x its penalty per metre (Dorothy)
REPORT = Path(OPT.get("report", ROOT / "projects/mosh-pit-wraps/review/stage5-uv.json"))
PIECES = ["MP_ThighTapes", "MP_CrossWrap", "MP_ArmStrap", "MP_ArmBuckle", "MP_ArmWrap", "MP_Bracer", "MP_BracerRing",
          "MP_Glove"]
COLL, TAG, ATTR = "MP_Wraps", "MP_Region", "MP_UVGroup"
R = dict(tape_r=80, tape_l=81, wrap_under=82, wrap_over=83,                  # create_mosh_pit_thigh_wraps.py
         band=84, tail=85, keeper=86, frame=87, prong=88,                     # create_mosh_pit_forearm_strap.py
         dark=89, ivory=90, top=91,                                           # create_mosh_pit_arm_wrap.py
         strip=92, top_rim=93, hand_rim=94, arcs=95, staple=96, ring=97,      # create_mosh_pit_bracer.py
         shell=98, lip=99)                                                    # create_mosh_pit_glove.py
MATERIAL = {80: "cloth", 81: "cloth", 82: "cloth", 83: "cloth", 84: "leather", 85: "leather", 86: "leather",
            87: "metal", 88: "metal", 89: "cloth", 90: "cloth", 91: "cloth", 92: "leather", 93: "leather",
            94: "leather", 95: "metal", 96: "metal", 97: "metal", 98: "leather", 99: "leather"}
RINGS = {80, 81, 82, 83, 84, 86, 91, 93, 94}   # limb_band / ring_part: closed round the limb
STRIPS = {85, 89, 90, 92}                      # limb_wrap / strip_part: open, capped
TURN_CUT = {89, 90, 92}                        # cut across once a turn
SMART = {87, 88, 96, 97}
STRAIGHT = sorted(RINGS | STRIPS | {R["lip"]})
ARC = 2                                        # every stadium here is built with arc=2 (the create scripts)


def regions(e, tag):
    return {f[tag] for f in e.link_faces}


def not_discs(faces, seams):
    out = []
    for comp in ul.components(faces, seams):
        chi, loops = ul.cut_topology(comp, seams)
        if not (chi == 1 and len(loops) == 1):
            out.append(comp)
    return out


def body_tree():
    V, T = ml.world_mesh(bpy.data.objects["HUM_F_NKD_Body_A_Mesh"], True)
    return BVHTree.FromPolygons(V, T, all_triangles=True)


BODY = None


def bone(name):
    rig = bpy.data.objects["Armature"]
    return rig.matrix_world @ rig.data.bones[name].head_local


# ----------------------------------------------------------------------------------- grids of swept stadiums
def grid_of(bm, laid, code, tag):
    """A region built as one ring_part or strip_part over a stadium (meshlib): its faces contiguous and i-major, each
    section P faces round (the stadium's segments), a strip's two caps (fans of P triangles) after them. Returns
    dict(faces, P, rows, sections, ring, row {face: j}, sec {face: i}, caps, vsec(i) -> the section's P vertices)."""
    fs = sorted((f for f in laid if f[tag] == code), key=lambda f: f.index)
    assert fs and fs[-1].index - fs[0].index + 1 == len(fs), f"region {code}: faces not contiguous"
    quads = [f for f in fs if len(f.verts) == 4]
    caps = [f for f in fs if len(f.verts) == 3]
    assert quads == fs[:len(quads)], f"region {code}: caps before the grid"
    vs = [v.index for v in quads[0].verts]
    P = abs(vs[1] - vs[0])
    base = min(v.index for f in quads for v in f.verts)
    assert len(quads) % P == 0, f"region {code}: {len(quads)} quads, sections of {P}"
    ns = len(quads) // P
    ring = code in RINGS
    assert ring == (not caps) and (ring or len(caps) == 2 * P), f"region {code}: ring {ring}, caps {len(caps)}"
    nv = ns if ring else ns + 1                  # vertex sections
    row, sec = {}, {}
    for k, f in enumerate(quads):
        i, j = divmod(k, P)
        want = {base + i * P + j, base + ((i + 1) % nv) * P + j, base + ((i + 1) % nv) * P + (j + 1) % P,
                base + i * P + (j + 1) % P}
        assert {v.index for v in f.verts} == want, f"region {code}: face {k} isn't the grid's ({i}, {j})"
        row[f], sec[f] = j, i
    rows = (P - 2 - 2 * ARC) // 2
    assert P == 2 * rows + 2 + 2 * ARC and rows % 2 == 0, f"region {code}: {P} faces a section isn't a stadium"
    bm.verts.ensure_lookup_table()
    return dict(faces=quads, P=P, rows=rows, sections=ns, nv=nv, ring=ring, row=row, sec=sec, caps=caps,
                vsec=lambda i: [bm.verts[base + i * P + j] for j in range(P)])


def inner(g, f):
    """The stadium's inner face: segments between its d = 0 points (meshlib.stadium: rows // 2 + 1 points down from the
    middle of the inner face, then the arc, the outer face, the arc, rows // 2 points back up)."""
    j, h = g["row"][f], g["rows"] // 2
    return j < h or j >= g["P"] - h


def section_cut(bm, g, i):
    """The edges round vertex section i (the seam across the band there)."""
    ring = g["vsec"](i)
    out = set()
    for j in range(g["P"]):
        e = bm.edges.get((ring[j], ring[(j + 1) % g["P"]]))
        assert e is not None, "a section's edge is missing"
        out.add(e)
    return out


def arm_angle(p, side):
    """The angle (radians) of point p round the arm's bone chain, 0 on the arm's inner side (toward the body), and the
    chain point: shoulder, elbow, wrist and 5 cm past the wrist."""
    S, E, W = (bone(f"{b}_{side}") for b in ("Shoulder", "Elbow", "Wrist"))
    chain = [S, E, W, W + (W - E).normalized() * 0.05]
    best = None
    for a, b in zip(chain, chain[1:]):
        u = (b - a).normalized()
        t = max(0.0, min((b - a).length, (p - a).dot(u)))
        q = a + u * t
        if best is None or (p - q).length < best[0]:
            best = ((p - q).length, q, u)
    _, q, u = best
    X = Vector((-1.0 if side == "L" else 1.0, 0.0, 0.0))
    d_in = (X - u * X.dot(u)).normalized()
    e = u.cross(d_in)
    r = p - q
    return math.atan2(r.dot(e), r.dot(d_in))


def band_layout(bm, laid, co, tag):
    """Every region of the piece a stadium grid: inner face hidden, rings cut at their first section (the keeper at its
    section nearest the skin), wound strips once a turn on the arm's inner side."""
    global BODY
    groups, seams, info, straight_faces = {}, set(), {}, set()
    codes = sorted({f[tag] for f in laid})
    for code in codes:
        g = grid_of(bm, laid, code, tag)
        d_in = sum(BODY.find_nearest(f.calc_center_median())[3] for f in g["faces"] if inner(g, f))
        d_out = sum(BODY.find_nearest(f.calc_center_median())[3] for f in g["faces"] if not inner(g, f))
        n_in = sum(1 for f in g["faces"] if inner(g, f))
        mean_in, mean_out = d_in / n_in, d_out / (len(g["faces"]) - n_in)
        gi = dict(sections=g["sections"], faces_a_section=g["P"], rows=g["rows"],
                  inner_mm=round(mean_in * 1000, 2), rest_mm=round(mean_out * 1000, 2))
        if code != R["keeper"]:                  # the keeper's inner face lies on the band, not the skin
            assert mean_in < mean_out, f"region {code}: the 'inner' rows aren't nearer the skin"
        for f in g["faces"]:
            groups[f.index] = "hidden" if inner(g, f) else MATERIAL[code]
        for f in g["caps"]:
            groups[f.index] = "end"
        if g["ring"]:
            i = 0
            if code == R["keeper"]:
                i = min(range(g["nv"]), key=lambda k: sum(BODY.find_nearest(v.co)[3] for v in g["vsec"](k)))
            seams |= section_cut(bm, g, i)
            c = sum((v.co for v in g["vsec"](i)), Vector()) / g["P"]
            gi["cut_at_mm"] = [round(x * 1000) for x in c]
        elif code in TURN_CUT:
            th = [arm_angle(sum((v.co for v in g["vsec"](i)), Vector()) / g["P"], "L") for i in range(g["nv"])]
            cuts = [i for i in range(4, g["nv"] - 4)
                    if (th[i - 1] < 0) != (th[i] < 0) and abs(th[i]) < math.pi / 2 and abs(th[i - 1]) < math.pi / 2]
            for i in cuts:
                seams |= section_cut(bm, g, i)
            gi["turn_cuts"] = cuts
            # The first and last turns taper: limb_wrap clips the strip to a level line, so each end runs from a 3 mm
            # sliver to full width over a turn. Laid straight at its mean width a taper stretched 0.7-2.7x (the
            # bracer's first turn, 81% of it in sight, 2026-11-28); only the turns between lie straight.
            if cuts:
                straight_faces |= {f.index for f in g["faces"] if cuts[0] <= g["sec"][f] < cuts[-1]}
        info[str(code)] = gi
    seams |= ul.group_seams(laid, groups, tag)
    odd = not_discs(laid, seams)
    info.update(not_discs=len(odd), straight=sorted(c for c in codes if c not in TURN_CUT),
                straight_faces=sorted(straight_faces))
    return groups, seams, {f for c in odd for f in c}, info


# ----------------------------------------------------------------------------------- glove
def hand_segments():
    """The right hand's bone chain as segments (a, b, dorsal reference): the forearm, each metacarpal (wrist to the first
    knuckle), each finger's phalanges and a tip as long as its last bone, the thumb's. The back of the hand is -palm
    (the palm's normal from the wrist-to-middle-knuckle line and the index-to-pinky knuckle line, as the review's glove
    views); the thumb's nail faces along its flexion: the thumb curls about palm x radial (skinlib.hand_poses), so its
    nail is square to that axis and to its own length, on the back of the hand's side."""
    rig = bpy.data.objects["Armature"]
    E, W = bone("Elbow_R"), bone("Wrist_R")
    k1 = {f: bone(f"{f}Finger1_R") for f in ("Index", "Middle", "Ring", "Pinky")}
    al = (k1["Middle"] - W).normalized()
    radial = (k1["Index"] - k1["Pinky"]).normalized()
    pa = al.cross(radial).normalized()
    pa = pa if pa.z < 0 else -pa                 # out of the palm (it faces down and in at rest)
    back = -pa
    segs = [(E, W, back, "forearm")]
    for f in ("Index", "Middle", "Ring", "Pinky", "Thumb"):
        js = [bone(f"{f}Finger{k}_R") for k in (1, 2, 3)]
        tip = js[2] + (js[2] - js[1]).normalized() * rig.data.bones[f"{f}Finger3_R"].length
        js.append(tip)
        D = back
        if f == "Thumb":
            k = pa.cross(radial).normalized()
            D = k.cross((js[2] - js[1]).normalized()).normalized()
            D = D if D.dot(back) > 0 else -D
            segs.append((W, js[0], back, "thumb0"))
        else:
            segs.append((W, js[0], back, f"{f.lower()}0"))
        for n, (a, b) in enumerate(zip(js, js[1:])):
            segs.append((a, b, D, f"{f.lower()}{n + 1}"))
    return segs


def dorsal_side(p, segs):
    """(side, segment name): side > 0 on the back of the hand, < 0 on the palm, for point p, from its nearest segment."""
    best = None
    for a, b, D, name in segs:
        u = (b - a).normalized()
        t = max(0.0, min((b - a).length, (p - a).dot(u)))
        q = a + u * t
        dist = (p - q).length
        if best is None or dist < best[0]:
            d = (D - u * D.dot(u)).normalized()
            best = (dist, (p - q).dot(d), name)
    return best[1], best[2]


GLOVE_PEN_MM = 3.0     # a seam edge pays 1 + 30 x min(1, its far end's distance off its target line / 3 mm) [mine]
WEB_SHIFT_MM, WEB_R_MM = float(OPT.get("web-shift", 4.0)), float(OPT.get("web-r", 15.0))   # toward the palm at each finger web, back to 0 at R [mine]
SPIKE_DEG = float(OPT.get("spike", 0.0))   # a one-face corner on the path under this, the far side over 360 less it, moves across (0: off)


def glove_layout(bm, laid, co, tag):
    """The shell's seam is one path of edges from the cuff on the ulnar side, along the side of every finger in turn
    (pinky, ring, middle, index, thumb: up one side, round the tip, down the other side, across the web) and down the
    radial side to the cuff: the cheapest path through those six points, each edge paying for how far its end lies off
    its target line, the plane square to the back of the hand through its nearest bone. Faces classed by side one by
    one gave a seam that stepped from face to face (the remeshed quads don't line up with the side) and an outline that
    crossed itself, which the packer read wrongly (the halves and small islands overlapped, 2026-11-28).
    At the three webs between the fingers the target line runs WEB_SHIFT_MM toward the palm, so the seam crosses each
    web in a broad U below its lowest point and the back half keeps the web whole. A web is a saddle (390 degrees round
    its lowest point between the ring and middle fingers): a seam turning back sharply on it left one half 329 degrees
    there, and every unwrap (angle-based, conformal, minimum stretch at 20 and 200 rounds) folded the lobes over each
    other at the slot's end (2026-11-28)."""
    shell = [f for f in laid if f[tag] == R["shell"]]
    lip = [f for f in laid if f[tag] == R["lip"]]
    shell_set, lip_set = set(shell), set(lip)
    segs = hand_segments()
    s_of, seg_of = {}, {}
    for v in {v for f in shell for v in f.verts}:
        s_of[v.index], seg_of[v.index] = dorsal_side(v.co, segs)
    cuff = {v for f in lip for v in f.verts if any(g in shell_set for g in v.link_faces)}
    radial = (bone("IndexFinger1_R") - bone("PinkyFinger1_R")).normalized()
    along = (bone("MiddleFinger1_R") - bone("Wrist_R")).normalized()
    mid = sorted(v.co.dot(radial) for v in cuff)[len(cuff) // 2]
    c_uln = min((v for v in cuff if v.co.dot(radial) < mid), key=lambda v: abs(s_of[v.index]))
    c_rad = min((v for v in cuff if v.co.dot(radial) >= mid), key=lambda v: abs(s_of[v.index]))
    tips = []
    for f in ("pinky", "ring", "middle", "index", "thumb"):
        a, b = next((a, b) for a, b, _, n in segs if n == f"{f}3")
        u = (b - a).normalized()
        cand = [v for v in {v for g in shell for v in g.verts} if seg_of[v.index] == f"{f}3"]
        tips.append(max(cand, key=lambda v: v.co.dot(u) - 2.0 * abs(s_of[v.index])))
    way = [c_uln] + tips + [c_rad]
    adj = defaultdict(list)                      # the shell's inner edges; the cuff only at the two ends
    allowed = {v.index for f in shell for v in f.verts} - {v.index for v in cuff} | {c_uln.index, c_rad.index}
    for e in sorted({e for f in shell for e in f.edges}, key=ul.edge_key):
        a, b = (v.index for v in e.verts)
        if all(g in shell_set for g in e.link_faces) and len(e.link_faces) == 2 and a in allowed and b in allowed:
            adj[a].append((b, e))
            adj[b].append((a, e))

    def trace(target):
        pen = lambda i: min(1.0, abs(s_of[i] - target(i)) / (GLOVE_PEN_MM / 1000))      # noqa: E731
        cost = lambda v, u: (co[v] - co[u]).length * (1 + SEAM_PEN * pen(u))            # noqa: E731
        path, used, legs = [], set(), []
        for a, b in zip(way, way[1:]):
            keep = defaultdict(list, {k: [(u, e) for u, e in nb if u not in used or u == b.index]
                                      for k, nb in adj.items() if k not in used or k == a.index})
            leg = ul.dijkstra(keep, [a.index], [b.index], cost)
            vs = {v.index for e in leg for v in e.verts}
            used |= vs - {b.index}
            path.append(leg)
            off = [abs(s_of[v] - target(v)) * 1000 for v in vs]
            legs.append(dict(edges=len(leg), length_mm=round(sum(e.calc_length() for e in leg) * 1000),
                             off_line_mm_mean=round(sum(off) / len(off), 2), off_line_mm_max=round(max(off), 2)))
        return path, legs

    first, _ = trace(lambda i: 0.0)
    webs = []                                    # each web's lowest point: the most proximal vertex of the legs between
    for leg in first[1:4]:                       # pinky-ring, ring-middle, middle-index
        webs.append(min({v for e in leg for v in e.verts}, key=lambda v: v.co.dot(along)).co.copy())
    target = {}
    for f in shell:
        for v in f.verts:
            d = min((v.co - w).length for w in webs) * 1000
            target[v.index] = -WEB_SHIFT_MM / 1000 * max(0.0, 1 - d / WEB_R_MM)
    legs_e, legs = trace(target.get)
    path = set().union(*legs_e)
    # A face cut on three sides (by the path, or by the path and the cuff) is a tooth: the unwrap folds it over its
    # neighbours and the island's outline crosses itself (one on each half, at the radial end of the cuff, 2026-11-28).
    # The path takes its free side instead.
    inner_e = lambda e: len(e.link_faces) == 2 and all(g in shell_set for g in e.link_faces)    # noqa: E731
    teeth = 0
    while True:
        tooth = None
        for f in shell:
            free = [e for e in f.edges if inner_e(e) and e not in path]
            if len(f.edges) == 4 and len(free) == 1:
                tooth = f
                break
        if tooth is None:
            break
        path = (path - set(tooth.edges)) | set(free)
        teeth += 1
    # A spike: where the path turns back so sharply that one side of a vertex holds one face, its corner there under
    # SPIKE_DEG and the other side's faces over 360 - SPIKE_DEG, the slot between the far side's lobes closes to nothing
    # and its two sides cross (the middle-index web, 2026-11-28). The face goes across: the path takes its other sides.
    spikes, moved = 0, set()
    for _ in range(50):
        hit = None
        for v in {v for e in path for v in e.verts}:
            pe = [e for e in v.link_edges if e in path]
            if len(pe) != 2:
                continue
            for f in v.link_faces:
                if f in shell_set and f not in moved and len(f.verts) == 4 and all(e in f.edges for e in pe):
                    rest = sum(lp.calc_angle() for lp in v.link_loops if lp.face is not f and lp.face in shell_set)
                    ang = next(lp.calc_angle() for lp in v.link_loops if lp.face is f)
                    other = [e for e in f.edges if e not in pe]
                    if (math.degrees(ang) < SPIKE_DEG and math.degrees(rest) > 360 - SPIKE_DEG
                            and all(inner_e(e) and e not in path for e in other)):
                        hit = (pe, other, f)
                        break
            if hit:
                break
        if hit is None:
            break
        path = (path - set(hit[0])) | set(hit[1])
        moved.add(hit[2])
        spikes += 1
    groups = {f.index: "leather" for f in laid}
    seams = ul.group_seams(laid, groups, tag) | path    # the lip apart from the shell, and the shell's side seam
    halves = ul.components(shell, seams)
    assert len(halves) == 2, f"the side seam splits the shell into {len(halves)} parts"
    # the lip's cut: across it from the cuff point where the side seam starts, on the ulnar side
    lp, end = ul.grid_column(c_uln, lambda e: all(g in lip_set for g in e.link_faces))
    assert end.is_boundary, "the lip's cut stops inside it"
    seams |= set(lp)
    side = [sum(s_of[v.index] for f in h for v in f.verts) / (4 * len(h)) for h in halves]
    odd = not_discs(laid, seams)
    info = dict(halves=dict(back=len(halves[side.index(max(side))]), palm=len(halves[side.index(min(side))])),
                waypoints_mm=[[round(c * 1000) for c in v.co] for v in way], webs_mm=[[round(c * 1000) for c in w] for w in webs],
                legs=legs,
                teeth_smoothed=teeth, spikes_moved=spikes, seam_edges_shell=len(path), lip_cut_at_mm=[round(c * 1000) for c in c_uln.co], lip_cut_edges=len(lp),
                not_discs=len(odd), straight=[R["lip"]])
    return groups, seams, {f for c in odd for f in c}, info


# ----------------------------------------------------------------------------------- hardware
def smart_layout(bm, laid, co, tag):
    return {f.index: MATERIAL[f[tag]] for f in laid}, set(), set(laid), dict(parts=len(ul.components(laid, set())))


def bracer_layout(bm, laid, co, tag):
    """The strip and rims as bands; the arcs slit along their underside (the side against the strip)."""
    band = [f for f in laid if f[tag] != R["arcs"]]
    arcs = [f for f in laid if f[tag] == R["arcs"]]
    groups, seams, smart, info = band_layout(bm, band, co, tag)
    strip = [f for f in band if f[tag] == R["strip"]]
    tree = BVHTree.FromPolygons([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in strip])
    cost = ul.seam_cost(co, lambda p: min(1.0, tree.find_nearest(p)[3] / 0.002), SEAM_PEN)
    cuts, odd = set(), []
    for comp in ul.components(arcs, set()):
        c, o = ul.disc_cuts(comp, cuts, cost)
        cuts |= c
        odd += o
    for f in arcs:
        groups[f.index] = "metal"
    seams |= cuts | ul.group_seams(laid, groups, tag)
    info.update(arcs=len(ul.components(arcs, set())), arc_cut_edges=len(cuts), arcs_not_discs=len(odd))
    info["straight"] = [c for c in info["straight"] if c != R["arcs"]]
    return groups, seams, smart | {f for c in odd for f in c}, info


LAYOUT = {"MP_ThighTapes": band_layout, "MP_CrossWrap": band_layout, "MP_ArmStrap": band_layout,
          "MP_ArmBuckle": smart_layout, "MP_ArmWrap": band_layout, "MP_Bracer": bracer_layout,
          "MP_BracerRing": smart_layout, "MP_Glove": glove_layout}


# ----------------------------------------------------------------------------------- main
scene = bpy.context.scene
scene.tool_settings.use_uv_select_sync = True
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
objs = [bpy.data.objects[n] for n in PIECES]
coll = {o.name for o in bpy.data.collections[COLL].objects if o.type == "MESH"}
assert coll == set(PIECES), f"piece list and collection differ: {sorted(coll ^ set(PIECES))}"
for o in bpy.context.view_layer.objects:
    o.select_set(False)
for o in objs:
    assert o.matrix_world == o.matrix_world.Identity(4), f"{o.name}: the script reads local coordinates as world"

SPEC = {o.name: len(o.data.polygons) for o in objs}            # every face laid out: nothing mirrored
LAID = {o.name: list(range(len(o.data.polygons))) for o in objs}
FACE_GROUP, INFO = {}, {}
label = lambda name: name[len("MP_"):]          # noqa: E731

if "--check" in ARGS:                            # the gate on the saved UVs, nothing laid out (uv-layout.md: re-gate)
    for o in objs:
        vals = [0] * len(o.data.polygons)
        o.data.attributes[ATTR].data.foreach_get("value", vals)
        FACE_GROUP[o.name] = {i: GROUPS[vals[i]] for i in range(len(vals))}
    report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=label)
    print("OUT check", json.dumps({k: v for k, v in report.items() if k != "pieces"}))
    if "report" in OPT:
        Path(OPT["report"]).write_text(json.dumps(report, indent=1), encoding="utf-8")
    sys.exit(0)

BODY = body_tree()
FACE_GROUP, INFO = ul.lay_out(objs, LAID, LAYOUT, TAG, DENSITY, info=INFO)
UNFOLD = ul.unfold_islands(bpy.data.objects["MP_Glove"], LAID["MP_Glove"], dart_mm=float(OPT.get("dart", 0)))     # the folds at the finger webs
INFO["MP_Glove"]["unfold"] = UNFOLD
print("OUT glove unfold", UNFOLD)
pk = ul.pack_outlines(objs, LAID, lambda o, fs: False, MARGIN_PX / SIZE, rotate_method="AXIS_ALIGNED")
INFO["pack"] = {k: round(v, 4) if isinstance(v, float) else v for k, v in pk.items()}
print("OUT pack", INFO["pack"])
for o in objs:
    moved, left = ul.unflip(o, SPEC[o.name])
    if moved or left:
        INFO[o.name].update(unflip_moves=moved, flipped_after=left)
    me = o.data
    attr = me.attributes.get(ATTR) or me.attributes.new(ATTR, "INT", "FACE")
    attr.data.foreach_set("value", [GROUPS.index(FACE_GROUP[o.name][i]) for i in range(len(me.polygons))])

if "preview" in OPT:                             # before any check adds objects (uv-layout.md)
    bpy.ops.wm.save_as_mainfile(filepath=str((ROOT / OPT["preview"]).resolve()), copy=True)
    print("OUT preview saved", OPT["preview"])
report, layout = ul.uv_report(objs, SPEC, FACE_GROUP, SIZE, MARGIN_PX, DENSITY, INFO, label=label)
print("OUT report", json.dumps({k: v for k, v in report.items() if k != "pieces"}, indent=1))
for name, info in report["pieces"].items():
    print("OUT piece", name, json.dumps(info)[:800])
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(dict(report, info=INFO), indent=1, default=str), encoding="utf-8")
print("OUT report written", REPORT)
if "layout" in OPT:
    Path(OPT["layout"]).write_text(json.dumps(layout), encoding="utf-8")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
