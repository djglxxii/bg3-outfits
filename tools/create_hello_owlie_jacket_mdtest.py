"""Hello Owlie jacket, the Marvelous Designer test item (2026-12-07): the drape made a game piece.

The drape is tools/hello_owlie_md_jacket.py's (drape t: drafted fronts with a crew neck, a one-piece back, drafted set-in
sleeves, rib stand collar, rib hem band and rib cuffs, all Strengthened; notes in
projects/hello-owlie-jacket-md/review/drape-notes.md). The user: "Leave the collar, go ahead into Blender" (2026-12-07).

The live jacket (collection HO_Jacket, Larian's cut) is left as it is: this makes collection HOM_Jacket, objects HOM_*,
for the test item project hello-owlie-jacket-md, until the test item passes in game.

Steps, as tools/create_hello_owlie_jacket_md.py's (2026-11-30) and mdlib's:
- one welded sheet (MD's seams kept as UV seams, each face its MD piece in HO_MDPiece);
- the back's pits filled: the cloth caught on the edge of the crop top's back strap (3 mm proud, x 87-106 mm) in a
  dimple the user circled (2026-12-07: "Are you also fixing that dimple in the rear?");
- lifted 2.5 mm clear of the crop top, untangled;
- its thickness inward (THICK), a lining on every piece but the sleeves (never seen past the cuffs), a rim on every
  open edge (hem band, fronts, collar, cuffs);
- the owlbear cub patch on the back, as on the live jacket;
- the zip painted (as the live jacket's): its path along each front edge, from the hem band's foot to the collar's
  top, kept in review/stage3-jacket.json for the texture.

Objects (collection HOM_Jacket, material HO_Jacket, tags in HO_Region): HOM_Jacket (outside 100, lining 101, rim 102),
HOM_JacketMascot (50, rim 51).

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/create_hello_owlie_jacket_mdtest.py -- [--md-obj=<drape.obj>] [--save]

Body Type 2 (stage D, 2026-12-08), on hello-owlie-m.blend with its own drape (tools/hello_owlie_md_jacket.py body=m):
  --body=HUM_M --report=stage3-jacket-HUM_M.json --mascot-z=143.5 --mascot-w=142.5 (the patch's centre and width, from where the maps' patch
  silhouette lands on Body Type 2's back)
"""
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402
import mp_objlib as ob  # noqa: E402
import ho_patch  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a[2:].split("=", 1) for a in ARGS if a.startswith("--") and "=" in a)
SAVE = "--save" in ARGS
MD_OBJ = Path(OPT.get("md-obj", str(ROOT / "reference/game/hello-owlie/md-jacket/drape-xd-600.obj")))
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/hello-owlie-jacket/review"     # the outfit's jacket since 1.0.0.29 (the user, 2026-12-07); the trials in hello-owlie-jacket-md/review
BODY = OPT.get("body", "HUM_F")
REPORT = OPT.get("report", "stage3-jacket.json")
Z = lambda h_cm: h_cm * CM - H0
report = dict(md_obj=MD_OBJ.name)

THICK = 5.0 * MM            # the padded cloth's thickness, as the live jacket's [mine, 2026-11-29]
TAPE_W, TAPE_T, TOOTH = 9.0, 1.4, 4.5     # mm, as the live jacket's
PIT = 3.0 * MM              # a vertex this far below its neighbours' mean, on the back, is a pit [mine: the dimple at
                            # MD's 6 mm grid was 3.1 mm; at the 18 mm grid fold valleys reach 0.6-5 mm]
PIT_R = 30 * MM             # and the cloth within this of it is evened out [mine]
COLL = "HOM_Jacket"

body = bpy.data.objects[f"{BODY}_NKD_Body_A_Mesh"]
BV, BF = ml.world_mesh(body, True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)

if COLL not in bpy.data.collections:
    c_ = bpy.data.collections.new(COLL)
    bpy.context.scene.collection.children.link(c_)
coll = bpy.data.collections[COLL]
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def make(name, part, **kw):
    """ml.make_object, then moved into HOM_Jacket (out of wherever make_object linked it)."""
    o_, n_ = ml.make_object(name, part, "HO_Jacket", "HO_Jacket", tag_attr="HO_Region", **kw)
    for c in list(o_.users_collection):
        c.objects.unlink(o_)
    coll.objects.link(o_)
    return o_, n_


# ---- the drape: one welded sheet --------------------------------------------------------------------------------
V, pieces = mdlib.read_obj(MD_OBJ)
sheet, piece_of, names, flipped, seams = mdlib.garment(V, pieces, SKIN)
report["sheet"] = dict(verts=len(sheet.verts), faces=len(sheet.faces), pieces=names, turned=flipped, md_seam_edges=len(seams))


# ---- the back's pits ----------------------------------------------------------------------------------------------
def fill_pits(sheet, piece_of, names, keep="Back"):
    """Where the cloth was caught on something under it (a pinched dimple), even it out: every vertex of `keep` more
    than PIT below its neighbours' mean (along the outward normal) marks a pit; the cloth within PIT_R of a pit is
    moved toward its neighbours' mean wherever that moves it outward, 30 rounds, open edges and seams held. Folds are
    long valleys, shallower than PIT at a vertex; a pinch is a point."""
    nb = defaultdict(set)
    vert_piece = defaultdict(set)
    for f, p in zip(sheet.faces, piece_of):
        for k in range(len(f)):
            nb[f[k]].update((f[k - 1], f[(k + 1) % len(f)]))
            vert_piece[f[k]].add(names[p])
    held = {v for e in mdlib.open_edges(sheet.faces) for v in e} | {v for e in seams for v in e}
    P = np.array([tuple(v) for v in sheet.verts])
    N = mdlib.vertex_normals(sheet.verts, sheet.faces)
    N = np.array([tuple(n) for n in N])
    cand = [i for i in range(len(P)) if vert_piece[i] == {keep} and i not in held and nb[i]]
    depth = {i: float((P[list(nb[i])].mean(0) - P[i]) @ N[i]) for i in cand}
    pits = [i for i in cand if depth[i] > PIT]
    if not pits:
        return dict(pits=0)
    centres = P[pits]
    zone = [i for i in cand if np.min(np.linalg.norm(centres - P[i], axis=1)) < PIT_R]
    moved = np.zeros(len(P))
    for _ in range(30):
        Q = P.copy()
        for i in zone:
            m = P[list(nb[i])].mean(0)
            d = m - P[i]
            if d @ N[i] > 0:
                Q[i] = P[i] + 0.7 * d
                moved[i] += np.linalg.norm(0.7 * d)
        P = Q
    for i in zone:
        sheet.verts[i] = Vector(P[i])
    after = [float((P[list(nb[i])].mean(0) - P[i]) @ N[i]) for i in pits]
    return dict(pits=len(pits), deepest_mm=round(max(depth[i] for i in pits) / MM, 2),
                where_cm=[[round(c[0] / CM, 1), round((c[2] + H0) / CM, 1)] for c in centres[:6]],
                zone_vertices=len(zone), moved_max_mm=round(float(moved.max()) / MM, 2),
                after_deepest_mm=round(max(after) / MM, 2))


report["back_pits"] = fill_pits(sheet, piece_of, names)


# ---- across the upper body's hollows -------------------------------------------------------------------------------
def span_hollows(sheet, piece_of, names, zmin, rounds=40, keep=("Back", "Front L", "Front R")):
    """--span=<z metres> (Body Type 2, 2026-12-08): above zmin the body pieces span the hollows under them, as padded
    cloth does: each vertex not on an open edge or a seam is moved toward its neighbours' mean wherever that moves it
    outward (a membrane: concave places fill, convex ones stay), `rounds` rounds. The fresh review of Body Type 2's
    drape m1: the back dipping into the V between the trapezius ridges below the collar, the front sinking into the
    hollow before the armpit. Pushing the cloth out to the trunk's horizontal convex hull first (12.2 -> 2.6 mm deep)
    changed neither in the renders: those hollows run up and down the body, not round it."""
    nb = defaultdict(set)
    vp = defaultdict(set)
    for f, p in zip(sheet.faces, piece_of):
        for k in range(len(f)):
            nb[f[k]].update((f[k - 1], f[(k + 1) % len(f)]))
            vp[f[k]].add(names[p])
    held = {v for e in mdlib.open_edges(sheet.faces) for v in e} | {v for e in seams for v in e}
    P = np.array([tuple(v) for v in sheet.verts])
    N = np.array([tuple(n) for n in mdlib.vertex_normals(sheet.verts, sheet.faces)])
    zone = [i for i in range(len(P)) if vp[i] and vp[i] <= set(keep) and i not in held and nb[i]
            and (P[i][2] > zmin or vp[i] <= {"Sleeve L", "Sleeve R"})]
    P0 = P.copy()
    for _ in range(rounds):
        Q = P.copy()
        for i in zone:
            d = P[list(nb[i])].mean(0) - P[i]
            if d @ N[i] > 0:
                Q[i] = P[i] + 0.7 * d
        P = Q
    for i in zone:
        sheet.verts[i] = Vector(P[i])
    mv = np.linalg.norm(P[zone] - P0[zone], axis=1) / MM
    return dict(z_min=zmin, rounds=rounds, vertices=len(zone), moved_mm=dict(max=round(float(mv.max()), 1),
                p95=round(float(np.percentile(mv, 95)), 1), over_1mm=int((mv > 1).sum())))


if "span" in OPT:
    # --span=<z>[,sleeves] : with "sleeves" the sleeves span the arm's muscles too, at any height (the third fresh review
    # of drape m1, D4: the sleeves showing biceps and forearm, the back the shoulder blades)
    z_, *more_ = OPT["span"].split(",")
    keep_ = ("Back", "Front L", "Front R") + (("Sleeve L", "Sleeve R") if "sleeves" in more_ else ())
    report["span_hollows"] = span_hollows(sheet, piece_of, names, float(z_), keep=keep_)


def relax_junctions(sheet, piece_of, names, rings=2, rounds=10):
    """--junctions=1 (Body Type 2, 2026-12-08): where three pieces meet (front, back and sleeve at the shoulder point;
    the collar's ends) MD leaves a small point standing out of the surface. The vertices there and `rings` rings round
    them are moved to their neighbours' mean, half a step a round (open edges held). The fresh review of drape m1:
    "small triangular spikes" at the shoulder seam crossing; Body Type 1 has the same at her left sleeve head."""
    nb = defaultdict(set)
    vp = defaultdict(set)
    for f, p in zip(sheet.faces, piece_of):
        for k in range(len(f)):
            nb[f[k]].update((f[k - 1], f[(k + 1) % len(f)]))
            vp[f[k]].add(names[p])
    held = {v for e in mdlib.open_edges(sheet.faces) for v in e}
    zone = {v for v, ps in vp.items() if len(ps) >= 3 and v not in held}
    core = len(zone)
    for _ in range(rings):
        zone |= {w for v in zone for w in nb[v] if w not in held}
    P = np.array([tuple(v) for v in sheet.verts])
    P0 = P.copy()
    for _ in range(rounds):
        Q = P.copy()
        for i in zone:
            Q[i] = P[i] + 0.5 * (P[list(nb[i])].mean(0) - P[i])
        P = Q
    for i in zone:
        sheet.verts[i] = Vector(P[i])
    mv = np.linalg.norm(P[list(zone)] - P0[list(zone)], axis=1) / MM
    return dict(junction_vertices=core, zone=len(zone), moved_mm_max=round(float(mv.max()), 2))


if OPT.get("junctions") == "1":
    report["junctions"] = relax_junctions(sheet, piece_of, names)


def ease_armpit_backs(sheet, gap_mm, x=(0.15, 0.34), z=(1.34, 1.60), fade_mm=40.0, sigma_mm=20.0):
    """--armpit-ease=<mm> (Body Type 2, 2026-12-08): the back of each armhole stands at least gap_mm off the skin. The
    user in game, 1.0.0.31, elf and human, idle and running: skin through the jacket behind each armpit. The drape lay
    4-6 mm off the back of his shoulder there (x 0.24-0.27, z 1.48-1.52); with the arm down the skin there swings back
    about 20 mm, and no weights kept up (the coat's, the body's at 30 or 10 mm: 22-30 mm through). A jacket has ease
    across the back for the arm to move. Each vertex behind the body (y < 0) in the box moves out along its normal by
    what it lacks of gap_mm, faded to nothing fade_mm outside the box, the move smoothed over sigma_mm (Gaussian)."""
    from mathutils.kdtree import KDTree
    P = np.array([tuple(v) for v in sheet.verts])
    N = np.array([tuple(n) for n in mdlib.vertex_normals(sheet.verts, sheet.faces)])
    f = fade_mm * MM
    ax = np.abs(P[:, 0])
    out_x = np.maximum(np.maximum(x[0] - ax, ax - x[1]), 0)
    out_z = np.maximum(np.maximum(z[0] - P[:, 2], P[:, 2] - z[1]), 0)
    out_y = np.maximum(P[:, 1] - 0.0, 0)
    t = np.clip(1 - np.sqrt(out_x ** 2 + out_z ** 2 + out_y ** 2) / f, 0, 1)
    w = t * t * (3 - 2 * t)
    ids = np.nonzero(w > 0)[0]
    lack = np.zeros(len(P))
    for i in ids:
        _, _, _, d = SKIN.find_nearest(Vector(P[i]))
        lack[i] = max(gap_mm * MM - d, 0) * w[i]
    kd = KDTree(len(ids))
    for k, i in enumerate(ids):
        kd.insert(P[i], k)
    kd.balance()
    s = sigma_mm * MM
    moved = []
    for i in ids:
        acc = ws = 0.0
        for co, k, dist in kd.find_range(P[i], 2.5 * s):
            g = np.exp(-0.5 * (dist / s) ** 2)
            acc += g * lack[ids[k]]
            ws += g
        m = max(acc / ws if ws else 0.0, lack[i] * 0.5)
        sheet.verts[i] = Vector(P[i] + m * N[i])
        moved.append(m / MM)
    moved = np.array(moved)
    return dict(gap_mm=gap_mm, vertices=int((moved > 0.1).sum()), moved_mm=dict(max=round(float(moved.max()), 1),
                p95=round(float(np.percentile(moved, 95)), 1)))


if "armpit-ease" in OPT:
    report["armpit_ease"] = ease_armpit_backs(sheet, float(OPT["armpit-ease"]))


# ---- the collar's ends flush with the front edges -------------------------------------------------------------------
def align_collar_ends(sheet, piece_of, names):
    """A maker sews the collar's end flush with the front's edge, so the zip tape runs on in one line. MD left a tab: at
    her left the collar's end edge runs on past the corner it shares with the front, a vertex 4 mm out and below it (the
    garment review, 2026-12-07: "a small pink tab sticking out", the zip line breaking there). Per side, every vertex of
    the collar alone on its end edge lower than 3 mm above that corner is laid on the line from the corner to the end
    edge's first vertex above that. (Moving the whole end across instead opened MD's unsewn seam end into a slit.)"""
    fo_ = {}
    for fi, f in enumerate(sheet.faces):
        for k in range(len(f)):
            fo_[(f[k], f[(k + 1) % len(f)])] = piece_of[fi]
    ov = defaultdict(set)
    for a_, b_ in mdlib.open_edges(sheet.faces):
        for v in (a_, b_):
            ov[v].add(names[fo_[(a_, b_)]])
    vp = defaultdict(set)
    for f, p in zip(sheet.faces, piece_of):
        for v in f:
            vp[v].add(names[p])
    P = np.array([tuple(v) for v in sheet.verts])
    out = {}
    for sgn, front in ((1, "Front L"), (-1, "Front R")):
        fe = [v for v, n in ov.items() if front in n and abs(P[v][0]) < 0.08]
        T = max(fe, key=lambda v: P[v][2])
        ends = [v for v, n in ov.items() if vp[v] == {"Collar"} and sgn * P[v][0] > -0.005 and np.linalg.norm(P[v] - P[T]) < 0.04]
        low = [v for v in ends if P[v][2] < P[T][2] + 3 * MM]
        up = [v for v in ends if P[v][2] >= P[T][2] + 3 * MM]
        moved = []
        if low and up:
            U = P[min(up, key=lambda v: P[v][2])]
            for v in sorted(low, key=lambda v: P[v][2]):
                t = 0.5 if len(low) == 1 else 0.25 + 0.5 * sorted(low, key=lambda w: P[w][2]).index(v) / (len(low) - 1)
                q = P[T] + t * (U - P[T])
                # off the line 1.5 mm, toward the nearest inner vertex of the collar: on it, the tab's one face
                # (corner, tab, next) is flat, and the export refuses a zero-area triangle
                inner = np.array([w for w in range(len(P)) if vp[w] == {"Collar"} and w not in ov])
                k_ = inner[np.argmin(np.linalg.norm(P[inner] - q, axis=1))]
                q = q + 1.5 * MM * (P[k_] - q) / np.linalg.norm(P[k_] - q)
                moved.append(round(float(np.linalg.norm(q - P[v])) / MM, 1))
                sheet.verts[v] = Vector(q)
        out[front] = dict(tab_vertices=len(low), moved_mm=moved)
    return out


report["collar_ends"] = align_collar_ends(sheet, piece_of, names)

# ---- over the crop top, then its thickness -----------------------------------------------------------------------
# everything worn under it: the crop top, and the cutoffs' yoke and the belt where the hem band reaches them (the
# lining crossed the cutoffs 174 times with the crop top alone, 2026-12-07)
TV, TF = [], []
for nm in ("HO_CropTop", "HO_Mascot", "HO_Cutoffs", "HO_Yoke", "HO_Belt", "HO_Buckle", "HO_Loops"):
    if nm in bpy.data.objects:
        v_, f_ = ml.world_mesh(bpy.data.objects[nm], True)
        TF += [tuple(i + len(TV) for i in f) for f in f_]
        TV += [tuple(v) for v in v_]
TOPT = BVHTree.FromPolygons([tuple(v) for v in TV], TF, all_triangles=True)
report["sheet_over_top"] = mdlib.clear_layer(sheet, SKIN, TOPT)


def lift_crossings(sheet, under, step=0.6 * MM, rounds=15):
    """The sheet's faces that pass through what is under it (an 18 mm triangle cuts a curved crop top though each of its
    corners is clear): their corners moved outward by `step`, their neighbours half that, until none cross."""
    out = []
    for _ in range(rounds):
        st = BVHTree.FromPolygons(sheet.verts, [tuple(f) for f in sheet.faces])
        hit = {a for a, _ in st.overlap(under)}
        out.append(len(hit))
        if not hit:
            break
        Nn = mdlib.vertex_normals(sheet.verts, sheet.faces)
        vs = {v for fi in hit for v in sheet.faces[fi]}
        ring = {w for f in sheet.faces if vs & set(f) for w in f} - vs
        for v in vs:
            sheet.verts[v] = sheet.verts[v] + Nn[v] * step
        for v in ring:
            sheet.verts[v] = sheet.verts[v] + Nn[v] * (step / 2)
    return out


report["sheet_lifted_off_under"] = lift_crossings(sheet, TOPT)
report["sheet_untangle"] = mdlib.untangle(sheet)
UNDER = BVHTree.FromPolygons([tuple(v) for v in BV] + [tuple(v) for v in TV], [tuple(f) for f in BF] + [tuple(i + len(BV) for i in f) for f in TF])
lined = {i for i, n in enumerate(names) if not n.startswith("Sleeve")}
shell, info = mdlib.shell(sheet, piece_of, THICK, body=UNDER, lined=lined)
d_mm = info["depth"] / MM
report["shell"] = dict(crossings_by_round=info["crossings"], flat_vertices=info["flat"], sheet_crossings=info["sheet_crossings"],
                       depth_mm=dict(p5=round(float(np.percentile(d_mm, 5)), 1), median=round(float(np.median(d_mm)), 1)),
                       unlined=[n for i, n in enumerate(names) if i not in lined])


def thin_lining(shell, info, under, rounds=12):
    """Where a lining or rim face still passes through what is under the jacket (the crop top), its inner vertices
    moved 40% of the way back to their outer ones, until none cross."""
    sheet_of = {li: si for si, li in info["lining_of"].items()} if isinstance(info["lining_of"], dict) else         {li: si for si, li in enumerate(info["lining_of"]) if li is not None and li >= 0}
    out = []
    for _ in range(rounds):
        st = BVHTree.FromPolygons(shell.verts, [tuple(f) for f in shell.faces])
        hit = {a for a, _ in st.overlap(under)}
        out.append(len(hit))
        if not hit:
            break
        for v in {v for fi in hit for v in shell.faces[fi]}:
            if v in sheet_of:
                o_ = shell.verts[sheet_of[v]]
                shell.verts[v] = shell.verts[v] + (o_ - shell.verts[v]) * 0.4
    return out


report["lining_thinned_off_under"] = thin_lining(shell, info, TOPT)
NV = len(sheet.verts)
jk, n_tris = make("HOM_Jacket", shell, sharp_tags=((100, 102), (101, 102)))
mdlib.mark_seams(jk, seams, offset=NV)
mdlib.write_int_attribute(jk, "HO_MDPiece", info["piece_of"])
jk["md_pieces"] = json.dumps(names)
jk["md_source"] = MD_OBJ.name
tris = {"HOM_Jacket": n_tris}
N = info["normals"]
DEPTH = info["depth"]
SV = sheet.verts
SHEET = BVHTree.FromPolygons(SV, [tuple(f) for f in sheet.faces])
ALL = BVHTree.FromPolygons(shell.verts, shell.faces)
outer_of = lambda keep: BVHTree.FromPolygons(SV, [tuple(f) for f, p in zip(sheet.faces, piece_of) if keep(names[p])])

# ---- the front edges, for the zip ---------------------------------------------------------------------------------
edges = mdlib.open_edges(sheet.faces)
fo = {}
for fi, f in enumerate(sheet.faces):
    for k in range(len(f)):
        fo[(f[k], f[(k + 1) % len(f)])] = piece_of[fi]
# MD's open edges don't chain into whole loops here (the welded sheet's edge loops came out in 30-150 edge pieces), so
# each side's zip line is taken directly: on that side's front, collar end and hem band end, the open-edge vertex
# nearest the middle in every 4 mm of height, from the hem band's foot to the collar's top
open_v = defaultdict(set)
for a_, b_ in edges:
    nm = names[fo[(a_, b_)]]
    for v in (a_, b_):
        open_v[v].add(nm)
zips = []
for sgn, front in ((1, "Front L"), (-1, "Front R")):
    cand = [v for v, nms in open_v.items()
            if any(nm == front or (nm in ("Collar", "Hem Band") and sgn * SV[v].x > 0) for nm in nms)
            and abs(SV[v].x) < 0.08]
    zs = [SV[v].z for v in cand]
    lo, hi = min(zs), max(zs)
    ids = []
    for zb in np.arange(lo, hi + 1e-9, 4 * MM):
        inbin = [v for v in cand if zb <= SV[v].z < zb + 4 * MM]
        if inbin:
            ids.append(min(inbin, key=lambda v: sgn * SV[v].x))
    zips.append(ids)
report["zip_edges"] = [dict(vertices=len(z), x_cm=round(SV[z[0]].x / CM, 1), from_cm=round((SV[z[0]].z + H0) / CM, 1),
                            to_cm=round((SV[z[-1]].z + H0) / CM, 1)) for z in zips]
assert len(zips) == 2 and all(z_["vertices"] > 20 for z_ in report["zip_edges"]), report["zip_edges"]


def frame_at(p, t):
    """At a point of an open edge: the cloth's outward normal, its depth there, and u, the direction in the cloth's
    surface pointing past the edge."""
    q, nn, fi, _ = SHEET.find_nearest(p)
    f = sheet.faces[fi]
    i = min(f, key=lambda j: (SV[j] - p).length)
    nrm = N[i]
    u = t.cross(nrm).normalized()
    if SHEET.find_nearest(p + u * 6 * MM)[3] < 2 * MM:     # that way lies cloth: turn round
        u = -u
    return nrm, float(DEPTH[i]), u


def path_points(ids, step_mm, passes=20):
    """Points every step_mm along the edge through `ids`, the edge smoothed first (ends held): picked one vertex per
    4 mm of height, it zigzags, and a tape laid on it crossed itself 9,226 times (2026-12-07)."""
    pts = [Vector(SV[i]) for i in ids]
    for _ in range(passes):
        pts = [pts[0]] + [(pts[k - 1] + 2 * pts[k] + pts[k + 1]) / 4 for k in range(1, len(pts) - 1)] + [pts[-1]]
    at, length = ml.polyline(pts)
    k = max(2, int(length / (step_mm * MM)))
    return [(*at(length * j / k), length * j / k) for j in range(k + 1)], length


made = {}


def finish(name, part, sharp=None):
    ob.weld(part)
    ml.tidy(part)
    o_, n_ = make(name, part, sharp_angle=sharp)
    made[name], tris[name] = part, n_
    return o_


# ---- the mascot on the back (as on the live jacket: 11.3 cm wide, centred 136 cm up, 1.8 mm proud) -----------------
ART = ROOT / "projects/hello-owlie/art/mascot/owlie-full.png"
M_W, M_Z, M_T = float(OPT.get("mascot-w", 113.0)), float(OPT.get("mascot-z", 136.0)), 1.8
# --mascot-w: on Body Type 2 the maps' grey silhouette under the patch (painted where Body Type 1's patch sits) is graded
# with the back, 138 x 168 mm against the patch's 109 x 146 (measured 2026-12-08): the patch is scaled to cover it, its
# grid with it (cell_mm), so its topology and UVs stay Body Type 1's
BACK_OUT = outer_of(lambda nm: nm == "Back")
mascot, m_h, m_box = ho_patch.patch(ART, BACK_OUT, Vector((0.0, 0.0, Z(M_Z))), Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)),
                                     M_W, M_T, cell_mm=4.0 * M_W / 113.0)
report["mascot_patch"] = dict(art=ART.relative_to(ROOT).as_posix(), centre_cm=[0.0, M_Z], width_mm=M_W, height_mm=round(m_h, 1),
                              proud_mm=M_T, art_crop_px=list(m_box), on="back")
finish("HOM_JacketMascot", mascot, sharp=50)

# ---- the zip: painted, as on the live jacket (its zip is painted: projects/hello-owlie-jacket/review/stage3-jacket.json);
# small hardware is painted, not built (the user, 2026-12-03). Its path along each front edge is kept for the texture.
zip_path = {}
for ids, side in zip(zips, ("L", "R")):
    zpath, zlen = path_points(ids, 6.0)
    zip_path[side] = {"front": [[round(c_, 5) for c_ in p] for p, t, s in zpath]}     # texture_hello_owlie.py's form
report["zip_path"] = zip_path
report["zip_length_mm"] = {k: round(sum((Vector(a2) - Vector(b2)).length for a2, b2 in zip(v["front"][1:], v["front"][:-1])) / MM, 1)
                           for k, v in zip_path.items()}

# ---- checks -------------------------------------------------------------------------------------------------------
gapmm = ml.skin_offsets(SV, SKIN)
report["off_skin_mm"] = dict(p1=round(float(np.percentile(gapmm, 1)), 1), p5=round(float(np.percentile(gapmm, 5)), 1),
                             median=round(float(np.median(gapmm)), 1), max=round(float(gapmm.max()), 1))
report["sheet_x_body_triangle_pairs"] = mdlib.sheet_body_hits(sheet, SKIN)[1]
item = ["HOM_Jacket", "HOM_JacketMascot"]
others = [nm for nm in ("HO_CropTop", "HO_Mascot", "HO_Belt", "HO_Cutoffs", "HO_Yoke", "HO_Garters") if nm in bpy.data.objects]
meshes = {nm: ml.world_mesh(bpy.data.objects[nm], True) for nm in item + others}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v and k in item}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items() if a in item or b in item}
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / REPORT).write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v, default=str)[:700]}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
