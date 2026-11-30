"""Hello Owlie stage 3, item 2, redone (2026-11-30): the padded jacket as draped in Marvelous Designer.

The user, 2026-11-30: "if you can built a correct jacket with MD and have it 'hang' correctly on the model, then we can
tweak what we have with that". The drape is n2 (Documents/MarvelousDesigner-HelloOwlie/ho-jacket-md-07-finish-n2.zprj,
its OBJ finish-n2.obj): a quilted-knit shell of two fronts cut in one with a shawl collar (pressed along the user's
roll line), a back and two sleeves, rib cuffs and a rib hem band in three pieces. The user passed it on the posed
preview ("Yes, move on"). It replaces the generated jacket of tools/create_hello_owlie_jacket.py, whose pieces are
kept hidden in collection v1_HO_Jacket (prefix v1_).

The drape is the outside of the cloth; mdlib makes it a game piece (`.claude/skills/bg3-outfit-blender/scripts/
mdlib.py`): welded at MD's seams, given its thickness inward (a lining, and a rim on the open edges: hem, cuffs, fronts
and the collar's edge), the sleeves left unlined (never seen past the cuffs; their undersides crumple in the armpit).
MD's seams become the UV seams, and each face keeps its MD piece (HO_MDPiece; the names in the object's md_pieces).

Made on their own and put on, as before (tools/create_hello_owlie_jacket.py has the readings and the user's picks):
- the collar's fur roll (42 mm across, the user's pick D), now along the turned collar's edge from one breakpoint over
  the back of the neck to the other (--fur). Not yet right: the turned edge is ragged at MD's particle size and stands
  off the shoulders by a varying few mm, and both a C wrapped round it and a D resting on it still cut the jacket in
  hundreds of places as they shrank; left out of the first test build (1.0.0.7) to judge the drape in game first;
- the mascot patch on the back (tools/ho_patch.py);
- the zip: a tape along each front edge with its teeth, from the hem band's corner up to the breakpoint; the pull at
  her left hem.

Objects (collection HO_Jacket, material HO_Jacket, tags in HO_Region): HO_Jacket (outside 100, lining 101, rim 102),
HO_JacketFur (core 110, fibre shells 111 and 112), HO_Zip (tape and teeth 104, pull 105), HO_JacketMascot (50, rim 51).

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/create_hello_owlie_jacket_md.py -- [--md-obj=<garment.obj>] [--fur] [--save]
"""
import json
import math
import sys
import time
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
FUR = "--fur" in ARGS          # the collar's fur roll: not yet right on the MD collar (2026-11-30), left out of 1.0.0.7
MD_OBJ = Path(OPT.get("md-obj", str(Path.home() / "Documents/MarvelousDesigner-HelloOwlie/finish-n2.obj")))
T0 = time.time()
MM, CM, H0 = 0.001, 0.01, 0.0068
REVIEW = ROOT / "projects/hello-owlie-jacket/review"
Z = lambda h_cm: h_cm * CM - H0
report = dict(md_obj=MD_OBJ.name)

THICK = 5.0 * MM            # the padded cloth's thickness, as the generated jacket's [mine, 2026-11-29]
FUR_R = 21.0 * MM           # the collar's fur roll, 42 mm across (the user's pick D, 2026-11-29)
TAPE_W, TAPE_T, TOOTH = 9.0, 1.4, 4.5     # mm, as before

body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
rig = bpy.data.objects["Armature"]
BV, BF = ml.world_mesh(body, True)
SKIN = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)

# ---- the generated jacket kept hidden, once --------------------------------------------------------------------
coll = bpy.data.collections["HO_Jacket"]
if "v1_HO_Jacket" not in bpy.data.collections:
    v1 = bpy.data.collections.new("v1_HO_Jacket")
    bpy.context.scene.collection.children.link(v1)
    for o in list(coll.objects):
        coll.objects.unlink(o)
        v1.objects.link(o)
        o.name = "v1_" + o.name
        o.data.name = "v1_" + o.data.name
    v1.hide_render = True
    bpy.context.view_layer.layer_collection.children["v1_HO_Jacket"].exclude = True
    report["kept_v1"] = sorted(o.name for o in v1.objects)
for o in list(coll.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# ---- the drape: one welded sheet, then its thickness -----------------------------------------------------------
V, pieces = mdlib.read_obj(MD_OBJ)
sheet, piece_of, names, flipped, seams = mdlib.garment(V, pieces, SKIN)
report["sheet"] = dict(verts=len(sheet.verts), faces=len(sheet.faces), pieces=names, turned=flipped, md_seam_edges=len(seams))
# MD draped it over the bare body: lift it 2.5 mm clear of the crop top it is worn over [mine], then let the
# lining stay off the top as it stays off the skin
TOP = bpy.data.objects["HO_CropTop"]
TV, TF = ml.world_mesh(TOP, True)
TOPT = BVHTree.FromPolygons([tuple(v) for v in TV], TF, all_triangles=True)
report["sheet_over_top"] = mdlib.clear_layer(sheet, SKIN, TOPT)
report["sheet_untangle"] = mdlib.untangle(sheet)
UNDER = BVHTree.FromPolygons([tuple(v) for v in BV] + [tuple(v) for v in TV], [tuple(f) for f in BF] + [tuple(i + len(BV) for i in f) for f in TF])
lined = {i for i, n in enumerate(names) if not n.startswith("Sleeve")}
shell, info = mdlib.shell(sheet, piece_of, THICK, body=UNDER, lined=lined)
d_mm = info["depth"] / MM
report["shell"] = dict(crossings_by_round=info["crossings"], flat_vertices=info["flat"], sheet_crossings=info["sheet_crossings"],
                       depth_mm=dict(p5=round(float(np.percentile(d_mm, 5)), 1), median=round(float(np.median(d_mm)), 1)),
                       unlined=[n for i, n in enumerate(names) if i not in lined])
NV = len(sheet.verts)
jk, n_tris = ml.make_object("HO_Jacket", shell, "HO_Jacket", "HO_Jacket", tag_attr="HO_Region", sharp_tags=((100, 102), (101, 102)))
mdlib.mark_seams(jk, seams, offset=NV)
mdlib.write_int_attribute(jk, "HO_MDPiece", info["piece_of"])
jk["md_pieces"] = json.dumps(names)
jk["md_source"] = MD_OBJ.name
tris = {"HO_Jacket": n_tris}
N = info["normals"]
DEPTH = info["depth"]
SV = sheet.verts
SHEET = BVHTree.FromPolygons(SV, [tuple(f) for f in sheet.faces])
ALL = BVHTree.FromPolygons(shell.verts, shell.faces)
outer_of = lambda keep: BVHTree.FromPolygons(SV, [tuple(f) for f, p in zip(sheet.faces, piece_of) if keep(names[p])])

# ---- the open edges: the main loop (hem, fronts, collar) and the cuffs -----------------------------------------
edges = mdlib.open_edges(sheet.faces)
fo = {}
for fi, f in enumerate(sheet.faces):
    for k in range(len(f)):
        fo[(f[k], f[(k + 1) % len(f)])] = piece_of[fi]
loop = max(mdlib.edge_loops(edges), key=len)
nxt = dict(edges)
pc = [names[fo[(v, nxt[v])]] for v in loop]                    # the piece each loop edge belongs to
zc = lambda i: (SV[i].z + H0) / CM


def breakpoint(front, sgn):
    """Where the front edge stops rising and turns out as the lapel: its point nearest the middle, 140-152 cm."""
    cand = [k for k, v in enumerate(loop) if pc[k] == front and 140 < zc(v) < 152]
    return min(cand, key=lambda k: sgn * SV[loop[k]].x)


bL, bR = breakpoint("FrontL", 1), breakpoint("FrontR", -1)
n = len(loop)
arc = lambda a, b: [loop[(a + k) % n] for k in range((b - a) % n + 1)]
fur_ids = arc(bL, bR) if any(pc[(bL + k) % n] == "Back" for k in range((bR - bL) % n)) else arc(bR, bL)[::-1]
assert any(pc[loop.index(v)] == "Back" for v in fur_ids)


def zip_ids(b, step):
    """From the breakpoint along the front edge away from the collar, down to the hem band's corner."""
    out, k = [loop[b]], b
    while True:
        k2 = (k + step) % n
        a_, c_ = SV[loop[k]], SV[loop[k2]]
        piece = pc[k] if step > 0 else pc[k2]
        if piece.startswith("Band") and abs((c_ - a_).z) < 0.5 * (c_ - a_).length:
            return out[::-1]                                  # bottom first
        out.append(loop[k2])
        k = k2


to_back = 1 if loop[(bL + 1) % n] in fur_ids else -1
zipL, zipR = zip_ids(bL, -to_back), zip_ids(bR, to_back)
report["edges"] = dict(breakpoints_cm=[[round(SV[loop[b]].x / CM, 1), round(zc(loop[b]), 1)] for b in (bL, bR)],
                       fur_path_vertices=len(fur_ids), zip_vertices=[len(zipL), len(zipR)],
                       zip_bottom_cm=[round(zc(z[0]), 1) for z in (zipL, zipR)])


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


def path_points(ids, step_mm):
    pts = [Vector(SV[i]) for i in ids]
    at, length = ml.polyline(pts)
    k = max(2, int(length / (step_mm * MM)))
    out = []
    for j in range(k + 1):
        p, t = at(length * j / k)
        out.append((p, t, length * j / k))
    return out, length


# ---- the collar's fur roll -------------------------------------------------------------------------------------
# The turned collar lies on the jacket (3 mm under it, the 10th percentile along the edge), so a roll wrapped round its
# edge cut the jacket everywhere (354 crossings, more as it shrank). It is a D instead: it rests on the collar's
# visible face (the lining's side), runs over the edge and down onto whatever lies past it, every point kept FLOOR
# clear of the jacket, the top and the body.
FLOOR = 1.2 * MM
OTHER = BVHTree.FromPolygons([tuple(v) for v in list(shell.verts) + [Vector(b) for b in BV] + [Vector(t_) for t_ in TV]],
                             [tuple(f) for f in shell.faces] + [tuple(i + len(shell.verts) for i in f) for f in BF]
                             + [tuple(i + len(shell.verts) + len(BV) for i in f) for f in TF])


def floored(q, m):
    """q kept FLOOR off the nearest surface, on the side `m` (the roll's up) says it should be."""
    h, hn, _, d = OTHER.find_nearest(q)
    if h is None:
        return q
    hn = hn if hn.dot(m) > 0 else -hn
    s_ = (q - h).dot(hn)
    return q + hn * (FLOOR - s_) if s_ < FLOOR else q


fpath, flen = path_points(fur_ids, 4.0)
sections = []
for p, t, s in fpath:
    nrm, dep, u = frame_at(p, t)
    thin = max(0.12, ml.smoothstep(0.0, 0.05, min(s, flen - s)))
    sections.append(dict(p=p, t=t, m=-nrm, u=u, dep=dep, R=FUR_R * thin, thin=thin))
for _ in range(6):                                              # even the frames along the edge
    for key in ("m", "u"):
        vals = [sc[key].copy() for sc in sections]
        for k, sc in enumerate(sections):
            sc[key] = (vals[max(0, k - 1)] + vals[k] * 2 + vals[min(len(vals) - 1, k + 1)]).normalized()
SCALE = [1.0] * len(sections)
ANG = [150, 120, 90, 60, 30, 0, -30, -60]


def fur_rows():
    rows = []
    for sc, k in zip(sections, SCALE):
        p, m, u, R = sc["p"], sc["m"], sc["u"], sc["R"] * k
        lin = p + m * sc["dep"]                                  # the visible face at the edge
        c = lin - u * (0.3 * R) + m * (0.55 * R)
        back = lin - u * (0.3 * R + 0.85 * R)
        h, hn, _, _ = OTHER.find_nearest(back)
        row = [floored(h, m)]                                    # its foot on the collar's face
        for a in ANG:
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            q = c + u * (ca * (R if ca > 0 else 0.85 * R)) + m * (sa * R)
            row.append(floored(q, m))
        h2 = OTHER.ray_cast(p + u * (0.3 * R) + m * (0.3 * R), -m, 0.05)
        row.append(floored(h2[0], m) if h2[0] is not None else row[-1] - m * (0.3 * R))   # and past the edge, on what's below
        rows.append((row, c))
    return rows


def fur_core(rows):
    part = ml.Part()
    for k in range(len(rows) - 1):
        (ra, ca), (rb, cb) = rows[k], rows[k + 1]
        for i in range(len(ra) - 1):
            ob.quad(part, [ra[i], rb[i], rb[i + 1], ra[i + 1]], (ra[i] + ra[i + 1]) / 2 - ca, 110)
    return part


for rnd in range(8):                                             # shrink the roll where it still cuts anything
    rows = fur_rows()
    core = fur_core(rows)
    ct = BVHTree.FromPolygons(core.verts, core.faces)
    sets_ = ml.keyed(core.verts, core.faces)
    own_ = {a for a, b in ct.overlap(ct) if a < b and not (sets_[a] & sets_[b])}
    hit_faces = {a for a, _ in ct.overlap(OTHER)} | own_
    report.setdefault("fur_core_crossings_by_round", []).append(len(hit_faces))
    if not hit_faces:
        break
    per = len(ANG) + 1
    for fi in hit_faces:
        k = fi // per
        for kk in (k - 1, k, k + 1, k + 2):
            if 0 <= kk < len(SCALE):
                SCALE[kk] *= 0.85
jfur = core
# fibres: two see-through shells 3 and 6 mm out, on the full roll only; a shell face that would cut the roll, the
# jacket, the body or another shell face is left out (as the generated jacket's)
_core = BVHTree.FromPolygons(core.verts, core.faces)
kept = []
for off, tag_ in ((3.0, 111), (6.0, 112)):
    for k in range(2, len(rows) - 3):
        (ra, ca), (rb, cb) = rows[k], rows[k + 1]
        if min(sections[k]["thin"], sections[k + 1]["thin"]) < 0.85 or min(SCALE[k], SCALE[k + 1]) < 0.99:
            continue
        for i in range(1, len(ra) - 2):
            qa = [ra[i] + (ra[i] - ca).normalized() * (off * MM), rb[i] + (rb[i] - cb).normalized() * (off * MM),
                  rb[i + 1] + (rb[i + 1] - cb).normalized() * (off * MM), ra[i + 1] + (ra[i + 1] - ca).normalized() * (off * MM)]
            one = BVHTree.FromPolygons([tuple(q_) for q_ in qa], [(0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)])
            if one.overlap(_core) or one.overlap(OTHER):
                continue
            kept.append((qa, (ra[i] + ra[i + 1]) / 2 - ca, tag_, (k, i, off)))
_sv, _sf = [], []
for qa, _w, _t, _id in kept:
    _sf.append(tuple(range(len(_sv), len(_sv) + 4)))
    _sv += [tuple(q_) for q_ in qa]
bad_ = set()
if _sf:
    _st = BVHTree.FromPolygons(_sv, _sf)
    for a_, b_ in _st.overlap(_st):
        if a_ < b_:
            (ka, ia, oa), (kb, ib, ob_) = kept[a_][3], kept[b_][3]
            if not (oa == ob_ and abs(ka - kb) <= 1 and abs(ia - ib) <= 1):
                bad_.add(b_)
for k_, (qa, want_, tag_, _id) in enumerate(kept):
    if k_ not in bad_:
        ob.quad(jfur, qa, want_, tag_)
report["collar_fur"] = dict(radius_mm=FUR_R / MM, length_mm=round(flen / MM, 1), shell_faces=len(kept) - len(bad_),
                            shrunk_sections=sum(1 for k in SCALE if k < 0.99), smallest_scale=round(min(SCALE), 2))
made = {}


def finish(name, part, sharp=None):
    ob.weld(part)
    ml.tidy(part)
    o_, n_ = ml.make_object(name, part, "HO_Jacket", "HO_Jacket", tag_attr="HO_Region", sharp_angle=sharp)
    made[name], tris[name] = part, n_
    return o_


if FUR:
    finish("HO_JacketFur", jfur)

# ---- the mascot on the back (as before: 11.3 cm wide, centred 136 cm up, 1.8 mm proud) --------------------------
ART = ROOT / "projects/hello-owlie/art/mascot/owlie-full.png"
M_W, M_Z, M_T = 113.0, 136.0, 1.8
BACK_OUT = outer_of(lambda nm: nm == "Back")
mascot, m_h, m_box = ho_patch.patch(ART, BACK_OUT, Vector((0.0, 0.0, Z(M_Z))), Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)),
                                     M_W, M_T, cell_mm=4.0)
report["mascot_patch"] = dict(art=ART.relative_to(ROOT).as_posix(), centre_cm=[0.0, M_Z], width_mm=M_W, height_mm=round(m_h, 1),
                              proud_mm=M_T, art_crop_px=list(m_box), on="back")
finish("HO_JacketMascot", mascot, sharp=50)

# ---- the zip: a tape along each front edge, its teeth just past the edge, the pull at her left hem ---------------
FRONT_OUT = outer_of(lambda nm: nm.startswith("Front") or nm.startswith("BandF"))
zipp = ml.Part()
for ids, sgn in ((zipL, 1), (zipR, -1)):
    zpath, zlen = path_points(ids, 4.0)
    zpath = [z for z in zpath if z[2] < zlen - 0.02]             # stop 2 cm short of the breakpoint, under the lapel's turn
    rows_t, rows_b, edge_line, nrm_line, u_line = [], [], [], [], []
    for p, t, s in zpath:
        nrm, dep, u = frame_at(p, t)
        row_t, row_b = [], []
        for k in range(3):
            q, qn, _, _ = FRONT_OUT.find_nearest(p - u * ((0.6 + TAPE_W * k / 2) * MM))
            qn = qn if qn.dot(nrm) > 0 else -qn
            row_t.append(q + qn * ((TAPE_T + 1.5) * MM))
            row_b.append(q + qn * (1.5 * MM))
        rows_t.append(row_t)
        rows_b.append(row_b)
        edge_line.append(row_t[0])
        nrm_line.append(nrm)
        u_line.append(u)
    zipp.extend(ob.slab(rows_t, rows_b, 104, 104))
    cumz = np.concatenate([[0.0], np.cumsum([(a2 - b2).length for a2, b2 in zip(edge_line[1:], edge_line[:-1])])])
    for d_ in np.arange(TOOTH * MM / 2, cumz[-1] - TOOTH * MM / 2, TOOTH * MM):
        a_ = min(int(np.searchsorted(cumz, d_, side="right") - 1), len(edge_line) - 2)
        f_ = (d_ - cumz[a_]) / (cumz[a_ + 1] - cumz[a_])
        along = (edge_line[a_ + 1] - edge_line[a_]).normalized()
        n_ = nrm_line[a_].lerp(nrm_line[a_ + 1], f_).normalized()
        u_ = u_line[a_].lerp(u_line[a_ + 1], f_).normalized()
        c_ = edge_line[a_].lerp(edge_line[a_ + 1], f_) + u_ * (1.1 * MM) - n_ * (2.0 * MM)
        ex, ez, ey = u_ * (3.0 * MM), along * (1.3 * MM), n_ * (0.9 * MM)
        cs = [c_ + ex * a2 + ez * b2 + ey * c2 for a2 in (0.0, 1.0) for b2 in (-1, 1) for c2 in (-1, 1)]
        box = BVHTree.FromPolygons(cs, [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (1, 3, 7, 5), (0, 2, 6, 4)])
        if box.overlap(TOPT) or box.overlap(ALL):
            report["zip_teeth_left_out"] = report.get("zip_teeth_left_out", 0) + 1
            continue
        for ids_, want in (((0, 1, 3, 2), -ex), ((4, 5, 7, 6), ex), ((0, 1, 5, 4), -ez), ((2, 3, 7, 6), ez), ((1, 3, 7, 5), ey), ((0, 2, 6, 4), -ey)):
            ob.quad(zipp, [cs[i] for i in ids_], want, 104)
    if sgn > 0:                                                  # the pull: a tab hanging from the slider at her left hem
        low, nl = rows_t[0][1], nrm_line[0]
        side = u_line[0]
        g_t = [[low + side * ((a2 - 0.5) * 9 * MM) + nl * (4.0 * MM) + Vector((0, 0, -b2 * 24 * MM)) for b2 in np.linspace(0.3, 1.2, 5)] for a2 in (0, 0.5, 1)]
        g_b = [[q - nl * (2.0 * MM) for q in row] for row in g_t]
        zipp.extend(ob.slab(g_t, g_b, 105, 105))
        zipp.extend(ob.slab(g_b, g_t, 105, 105, walls=""))
finish("HO_Zip", zipp, sharp=40)

# ---- checks ---------------------------------------------------------------------------------------------------
gapmm = ml.skin_offsets(SV, SKIN)
report["off_skin_mm"] = dict(p1=round(float(np.percentile(gapmm, 1)), 1), p5=round(float(np.percentile(gapmm, 5)), 1),
                             median=round(float(np.median(gapmm)), 1), max=round(float(gapmm.max()), 1))
report["sheet_x_body_triangle_pairs"] = mdlib.sheet_body_hits(sheet, SKIN)[1]
item = ["HO_Jacket", "HO_JacketMascot", "HO_Zip"] + (["HO_JacketFur"] if FUR else [])
others = [nm for nm in ("HO_CropTop", "HO_Mascot", "HO_Belt", "HO_Cutoffs") if nm in bpy.data.objects]
meshes = {nm: ml.world_mesh(bpy.data.objects[nm], True) for nm in item + others}
own, pairs = ml.crossings(meshes)
report["self_crossings"] = {k: v for k, v in own.items() if v and k in item}
report["crossing_pairs"] = {f"{a} x {b}": v for (a, b), v in pairs.items() if a in item or b in item}
report["tris"] = tris
report["seconds"] = round(time.time() - T0, 1)
REVIEW.mkdir(parents=True, exist_ok=True)
(REVIEW / "stage3-jacket.json").write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v, default=str)[:700]}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
