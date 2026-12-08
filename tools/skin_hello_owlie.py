"""Hello Owlie stage 4: weights for all three items, each piece by what it is (after tools/skin_mosh_pit.py).

- on the skin: the shorts (the body's weights at the nearest allowed skin, evened over 8 mm); the crop top
  (skinlib.fitted_top_weights); the jacket (the body's weights at the nearest skin, evened over 15 mm; no head or
  neck bones anywhere, so the collar stays with the shoulders when the head turns);
- on another piece: belt, loops, eyelets, yoke, pockets, fly, rip threads and their backing read the shorts; the
  fringe goes from the shorts to the leg; the chest patch reads the top; the zip and the back patch read the jacket;
- a band round a limb moves as one ring: the thigh bands;
- a strap held at both ends: each garter strap goes from the belt's weights at its top to the thigh band's at its
  foot, by height, so it stays a straight line between the two when the leg moves;
- rigid, one weight set each: the belt buckle; the garter's ring, hearts and sliders (the strap's weights at their
  own height); the O-ring, rivets, adjuster, small ring and charm (the thigh band's); each pom-pom;
- closed footwear: upper, sole, fur, cord, patch and pom-poms share skinlib.FootwearWeights, so the boot moves as one.

Then each item is tested for crossings in check_garment's eight poses, and the garter straps' stretch is measured.

  blender.cmd --background reference/game/workbench/hello-owlie.blend --python-exit-code 1
      --python tools/skin_hello_owlie.py -- [--items=top,jacket,boots] [--save] [--no-poses]
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import skinlib as sl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAVE = "--save" in ARGS
ITEMS = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--items=")), "top,jacket,boots").split(",")
T0 = time.time()
MM, H0 = 0.001, 0.0068
body = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.endswith("_NKD_Body_A_Mesh")
            and not o.name.startswith("live_"))   # HUM_F, or HUM_M on hello-owlie-m.blend (2026-12-07)
rig = bpy.data.objects["Armature"]
BW, BV = sl.vertex_weights(body), sl.world_verts(body)
J = lambda n: rig.matrix_world @ rig.data.bones[n].head_local
ob_ = lambda n: bpy.data.objects[n]
report = {}
ARM = ("Shoulder", "Elbow", "Wrist", "Finger")


def share(i, keys, side=None):
    return sum(x for b, x in BW[i].items() if any(k in b for k in keys) and (side is None or b.endswith(side) or side + "_" in b))


def components(obj):
    me = obj.data
    V = sl.world_verts(obj)
    root = list(range(len(V)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    seen = {}
    for i, p in enumerate(V):
        k = (round(p.x, 5), round(p.y, 5), round(p.z, 5))
        if k in seen:
            root[find(i)] = find(seen[k])
        seen.setdefault(k, i)
    for e in me.edges:
        root[find(e.vertices[0])] = find(e.vertices[1])
    groups = {}
    for i in range(len(V)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values()), V


def from_surface(obj, src):
    return [sl.finish(src.weights_at(p)) for p in sl.world_verts(obj)]


def rigid_each(obj, fn):
    """One weight set per connected part: fn(centre) gives it."""
    groups, V = components(obj)
    w = [None] * len(V)
    for g in groups:
        wc = sl.finish(fn(sum((V[i] for i in g), Vector()) / len(g)))
        for i in g:
            w[i] = dict(wc)
    return w, len(groups)


done = {}


def bind(name, weights):
    sl.bind(ob_(name), rig, weights)
    done[name] = sl.summary(ob_(name), weights)


def ring_at(p, s, src):
    """A band round the thigh: the skin's weights where the ray from the thigh's axis through p lands, that leg only."""
    a, b = J("Hip" + s), J("Knee" + s)
    ab = b - a
    t = max(-0.3, min(1.3, (p - a).dot(ab) / ab.dot(ab)))
    foot = a + ab * t
    hit = src.tree.ray_cast(foot, (p - foot).normalized(), 0.3)
    w = sl.interp(hit[0], src.tris[hit[2]], src.verts, src.weights) if hit[0] is not None else src.weights_at(p)
    other = "_R" if s == "_L" else "_L"
    return {k: v for k, v in w.items() if not (k.endswith(other) or other + "_" in k)}


# ---- item 1: top, shorts, belt, garters ---------------------------------------------------------------------------
if "top" in ITEMS:
    torso = sl.SkinSource(body, lambda t, c: max(share(i, ARM) for i in t.vertices) < 0.3 and c.z < 1.30, BW, BV)
    cut = ob_("HO_Cutoffs")
    pts = sl.world_verts(cut)
    w_cut = [sl.finish(torso.weights_at(p)) for p in pts]
    w_cut = [sl.finish(w) for w in sl.spatial_smooth(pts, w_cut, 0.008)]
    bind("HO_Cutoffs", w_cut)
    shorts_src = sl.SkinSource(cut, weights=w_cut)
    for n in ("HO_Belt", "HO_Loops", "HO_Eyelets", "HO_Yoke", "HO_BackPockets", "HO_PocketEdges", "HO_CoinPocket", "HO_Fly", "HO_RipThreads",
              "HO_PocketBags"):
        if n in bpy.data.objects:                                # no rip threads since the openings are hearts
            bind(n, from_surface(ob_(n), shorts_src))
    leg = {s: sl.SkinSource(body, lambda t, c, s=s: (c.x > 0) == (s == "_L") and 0.45 < c.z < 1.05 and max(share(i, ARM) for i in t.vertices) < 0.2, BW, BV)
           for s in ("_L", "_R")}
    side_of = lambda c: "_L" if c.x > 0 else "_R"
    w = []
    for p in sl.world_verts(ob_("HO_Fringe")):
        d = shorts_src.tree.find_nearest(p)[3]
        k = sl.smooth((d - 0.006) / 0.012)
        acc = {}
        sl.add(acc, shorts_src.weights_at(p), 1 - k)
        if k > 0:
            sl.add(acc, leg[side_of(p)].weights_at(p), k)
        w.append(sl.finish(acc))
    bind("HO_Fringe", w)
    w, _ = rigid_each(ob_("HO_Buckle"), shorts_src.weights_at)
    bind("HO_Buckle", w)
    top = ob_("HO_CropTop")
    w_top = sl.fitted_top_weights(top, body, "HO_Region", panel_tags=(40, 42, 43), trims="surface")    # 45, the inside, from the outside
    bind("HO_CropTop", w_top)
    top_src = sl.SkinSource(top, weights=w_top)
    bind("HO_Mascot", from_surface(ob_("HO_Mascot"), top_src))
    # the garters
    g = ob_("HO_Garters")
    GV = sl.world_verts(g)
    tag = [a.value for a in g.data.attributes["HO_Region"].data]
    vtag = {}
    for poly in g.data.polygons:
        for vi in poly.vertices:
            vtag[vi] = tag[poly.index]
    ends = {}
    for s in ("_L", "_R"):
        strap = [GV[i] for i in range(len(GV)) if vtag.get(i) == 40 and side_of(GV[i]) == s]
        top_p, bot_p = max(strap, key=lambda q: q.z), min(strap, key=lambda q: q.z)
        ends[s] = (top_p.z, bot_p.z, sl.finish(shorts_src.weights_at(top_p)), sl.finish(ring_at(bot_p, s, leg[s])))

    STRAP = next((a_.split("=", 1)[1] for a_ in ARGS if a_.startswith("--strap=")), "under")

    def strap_w(p):
        """The strap's weights at p. --strap=line: the belt's at its top and the thigh band's at its foot, by height
        (a straight line between the two; in a deep bend it cuts through the hip). --strap=under (the default): what
        lies under it there, the shorts above their hem and the leg below, eased over 3 cm across the hem, so it
        folds at the hip as the leg does and lies on the thigh."""
        s_ = side_of(p)
        zt, zb, wt, wb = ends[s_]
        acc = {}
        if STRAP == "line":
            t = min(1.0, max(0.0, (zt - p.z) / (zt - zb)))
            sl.add(acc, wt, 1 - t)
            sl.add(acc, wb, t)
            return acc
        q = Vector((p.x, p.y, p.z))
        d = shorts_src.tree.find_nearest(q)[3]
        k = sl.smooth((d - 0.012) / 0.030)                           # 0 on the shorts, 1 well below them
        sl.add(acc, shorts_src.weights_at(q), 1 - k)
        if k > 0:
            sl.add(acc, ring_at(q, s_, leg[s_]), k)
        return acc

    def tag_verts(obj):
        t_ = [a.value for a in obj.data.attributes["HO_Region"].data]
        out = {}
        for poly in obj.data.polygons:
            for vi in poly.vertices:
                out[vi] = t_[poly.index]
        return out

    # The hanger (garment review 2026-12-06): belt-loop tab, D-ring, eye pins, small and big heart hang as one chain from
    # the belt loop, and the strap is riveted to the big heart. Each rigid link takes weights blended down the chain,
    # by height, from the shorts' at the tab to the strap's at the big heart: on the shorts' weights alone the big heart
    # sank 34 mm into the lifted thigh in the elf's sprint (twice the live build's); blended, neighbouring links move
    # nearly as one, so the eyes stay through each other. The strap above the big heart's tip blends into the heart's.
    # The thigh hardware (O-ring, band rivets, charm ring and charm) takes one set per side, the thigh's at the O-ring,
    # and the band and strap ends wrapped round its wires blend into it: rigid ring and per-vertex band crossed by 0.8
    # mm wherever the thigh deformed (118 pairs in the human idle).
    HV, htag = sl.world_verts(ob_("HO_Hearts")), tag_verts(ob_("HO_Hearts"))
    MV, mtag = sl.world_verts(ob_("HO_GarterMetal")), tag_verts(ob_("HO_GarterMetal"))
    m_groups, _ = components(ob_("HO_GarterMetal"))
    hang, oring = {}, {}
    for s in ("_L", "_R"):
        big = [HV[i] for i in range(len(HV)) if htag.get(i) == 43 and side_of(HV[i]) == s]
        tab = [GV[i] for i in range(len(GV)) if vtag.get(i) == 46 and side_of(GV[i]) == s]
        bc, tc = sum(big, Vector()) / len(big), sum(tab, Vector()) / len(tab)
        hang[s] = (sl.finish(shorts_src.weights_at(tc)), sl.finish(strap_w(bc)), tc.z, bc.z, min(q.z for q in big))
        rings_ = [g_ for g_ in m_groups if mtag.get(g_[0]) == 42 and side_of(MV[g_[0]]) == s]
        o_ring = max(rings_, key=lambda g_: max((MV[i] - MV[j]).length for i, j in ((g_[0], k_) for k_ in g_)))
        oc = sum((MV[i] for i in o_ring), Vector()) / len(o_ring)
        oring[s] = (oc, sl.finish(ring_at(oc, s, leg[s])), max(MV[i].z for i in o_ring))

    def chain_w(z, s_):
        w_tab, w_big, z_tab, z_big, _ = hang[s_]
        t = min(1.0, max(0.0, (z_tab - z) / (z_tab - z_big)))
        acc = {}
        sl.add(acc, w_tab, 1 - t)
        sl.add(acc, w_big, t)
        return sl.finish(acc)

    def near_ring(p, w, reach=0.030, fade=0.015):
        """w blended into the O-ring's weights within reach of its centre."""
        oc, w_or, _ = oring[side_of(p)]
        k = sl.smooth(1 - ((p - oc).length - reach) / fade)
        if k <= 0:
            return w
        acc = {}
        sl.add(acc, w, 1 - k)
        sl.add(acc, w_or, k)
        return acc

    def strap_hung(p):
        s_ = side_of(p)
        _, w_big, _, z_big, tip = hang[s_]
        k = sl.smooth((p.z - tip) / (z_big - tip))
        acc = {}
        sl.add(acc, strap_w(p), 1 - k)
        if k > 0:
            sl.add(acc, w_big, k)
        return near_ring(p, acc)

    w = []
    for i, p in enumerate(GV):
        t_ = vtag.get(i)
        if t_ == 40:
            w.append(sl.finish(strap_hung(p)))
        elif t_ == 46:
            w.append(hang[side_of(p)][0])
        else:
            w.append(sl.finish(near_ring(p, ring_at(p, side_of(p), leg[side_of(p)]))))
    bind("HO_Garters", w)

    def rigid_tagged(obj, fn):
        groups, V = components(obj)
        vt = tag_verts(obj)
        w = [None] * len(V)
        for g_ in groups:
            c = sum((V[i] for i in g_), Vector()) / len(g_)
            wc = sl.finish(fn(c, vt.get(g_[0])))
            for i in g_:
                w[i] = dict(wc)
        return w, len(groups)

    def hardware(c, t_):
        s_ = side_of(c)
        if t_ in (43, 44, 47):
            return chain_w(c.z, s_)                                   # the hanger chain
        if t_ == 48:
            return near_ring(c, strap_w(c))                           # the keepers, as the strap there
        if t_ == 49:
            return oring[s_][1]                                       # the charm hangs from the O-ring
        return near_ring(c, ring_at(c, s_, leg[s_]))                  # 42: O-ring, band rivets, charm ring

    for n in ("HO_GarterMetal", "HO_Hearts"):
        w, k = rigid_tagged(ob_(n), hardware)
        bind(n, w)
        report[f"{n}_rigid_parts"] = k
    report["garter_strap_ends"] = {s: dict(top_cm=round((v[0] + H0) * 100, 1), foot_cm=round((v[1] + H0) * 100, 1),
                                           top=dict(sorted(v[2].items(), key=lambda kv: -kv[1])[:3]), foot=dict(sorted(v[3].items(), key=lambda kv: -kv[1])[:3]))
                                   for s, v in ends.items()}

# ---- item 2: the jacket ------------------------------------------------------------------------------------------
if "jacket" in ITEMS:
    whole = sl.SkinSource(body, None, BW, BV) if True else None
    jk = ob_("HO_Jacket")
    pts = sl.world_verts(jk)
    no_head = lambda w_: {k: v for k, v in w_.items() if not any(h in k for h in ("Head", "Neck", "Jaw", "Eye"))} or w_
    w_j = [sl.finish(no_head(whole.weights_at(p))) for p in pts]
    # --jk-from=live (the MD test jacket's workbench copy, 2026-12-07): the weights of the live jacket (Larian's coat's,
    # hidden there as live_HO_Jacket) at the nearest point of its surface, instead of the bare body's.
    # The default where the copy has it: the elf's and the human's loops (idle, walk, run, sprint), worst frame, jacket
    # x crop top crossings, body's weights at 50 mm -> live jacket's at 30 mm: HUM idle 1,513 -> 808, walk 1,820 -> 912;
    # ELF idle 2,787 -> 1,161; the jacket's own 1,050 -> 832 (HUM idle). All under the arm, inside the jacket; the
    # posed renders show none of it (projects/hello-owlie-jacket-md/review/audit.md).
    JK_FROM = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-from=")),
                   "live" if jk.data.attributes.get("HO_MDPiece") is not None and "live_HO_Jacket" in bpy.data.objects else "body")
    if JK_FROM == "live" and "live_HO_Jacket" in bpy.data.objects:
        live_o = bpy.data.objects["live_HO_Jacket"]
        live_v = None
        if not body.name.startswith("HUM_F_"):
            # another body (Body Type 2, stage D, 2026-12-08): the live coat in this workbench still stands where Body
            # Type 1 wears it (only the top and boots were refitted), so its points are carried by the body map first,
            # its weights kept (the bones share their names)
            sys.path.insert(0, str(ROOT / "tools"))
            import refit_to_body as rb_
            m_ = np.load(ROOT / next((a.split("=", 1)[1] for a in ARGS if a.startswith("--map=")),
                                     f"reference/game/bodies/map_HUM_F_{body.name.split('_NKD')[0]}.npz"))
            s_, t_ = rb_.Surface(rb_.to_blender(m_["pos_a"]), m_["tris"]), rb_.Surface(rb_.to_blender(m_["pos_b"]), m_["tris"])
            lv = np.array([tuple(v) for v in sl.world_verts(live_o)])
            live_v = [Vector(q) for q in rb_.carry(lv, s_, t_)[0]]
            report["jacket_weights_from"] = f"live_HO_Jacket carried by the body map ({len(live_v)} vertices)"
        live_src = sl.SkinSource(live_o, verts=live_v)
        w_j = [sl.finish(no_head(live_src.weights_at(p))) for p in pts]
    # The MD jacket is evened over 50 mm, not 15: crossings with the arms forward (check_garment's pose) fell 4,296
    # (15 mm), 1,611 (30), 690 (50), 911 (70); arms raised 6-20; the other six poses none. Keeping the body panels on
    # the torso's bones made it worse (3,795 at 30 mm, 1,304 at 50): their fold is at the armhole seam (2026-11-30).
    md_ = jk.data.attributes.get("HO_MDPiece") is not None
    JK_SIGMA = float(next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-sigma=")),
                          "0.03" if JK_FROM == "live" else "0.05" if md_ else "0.015"))
    JK_TORSO = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-torso=")), "0") == "1"
    if JK_TORSO and jk.data.attributes.get("HO_MDPiece") is not None:
        # --jk-torso=1 (a trial, not the default): every vertex of the fronts, back and bands follows the torso only;
        # the sleeves and cuffs keep the arm, and the smoothing below joins the two across the armhole seam.
        pieces_ = json.loads(jk["md_pieces"])
        on_body = [False] * len(jk.data.vertices)
        on_arm = [False] * len(jk.data.vertices)
        mdp = jk.data.attributes["HO_MDPiece"].data
        for poly in jk.data.polygons:
            arm_ = pieces_[mdp[poly.index].value].startswith(("Sleeve", "Cuff"))
            for v_ in poly.vertices:
                (on_arm if arm_ else on_body)[v_] = True
        torso = lambda w_: {k: v for k, v in w_.items() if not any(a in k for a in ARM)} or w_
        w_j = [sl.finish(torso(w_)) if on_body[i] and not on_arm[i] else w_ for i, w_ in enumerate(w_j)]
        report["jacket_torso_only_vertices"] = sum(1 for i in range(len(w_j)) if on_body[i] and not on_arm[i])
    # --jk-cuff=1 (Body Type 2, 2026-12-08): the cuffs take the bare body's weights (the wrist's), not the carried
    # coat's; the smoothing below blends them into the sleeve. With the coat's, Body Type 2's cuffs crossed the wrist in
    # every loop frame (1,700-2,000 per loop at x 0.6-0.7, z 1.3), Body Type 1's none
    if next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-cuff=")), "0") == "1" and md_:
        pieces_ = json.loads(jk["md_pieces"])
        mdp = jk.data.attributes["HO_MDPiece"].data
        cuff_v = set()
        for poly in jk.data.polygons:
            if pieces_[mdp[poly.index].value].startswith("Cuff"):
                cuff_v.update(poly.vertices)
        for i in cuff_v:
            w_j[i] = sl.finish(no_head(whole.weights_at(pts[i])))
        report["jacket_cuff_body_weights"] = len(cuff_v)
    w_j = [sl.finish(w_) for w_ in sl.spatial_smooth(pts, w_j, JK_SIGMA)]
    # --jk-under=near,far (metres; Body Type 2, 2026-12-08): where the jacket lies over the crop top it moves with it,
    # taking the crop top's own weights at its nearest point, in full within `near` of it, blending out to `far`. Body
    # Type 2's fronts lie on a flat chest, 4-10 mm over the crop top, and with the coat's weights the two crossed in
    # every loop frame (1,500-4,100 face pairs against Body Type 1's 75-600)
    JK_UNDER = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-under=")), "")
    if JK_UNDER:
        near_, far_ = (float(x) for x in JK_UNDER.split(","))
        top_o = ob_("HO_CropTop")
        top_src = sl.SkinSource(top_o)
        moved_ = 0
        for i, p in enumerate(pts):
            q, _, _, d = top_src.tree.find_nearest(p)
            if d >= far_:
                continue
            k = 1.0 if d <= near_ else (far_ - d) / (far_ - near_)
            k = k * k * (3 - 2 * k)
            wt = top_src.weights_at(p)
            w_j[i] = sl.finish({b: (1 - k) * w_j[i].get(b, 0) + k * wt.get(b, 0) for b in set(w_j[i]) | set(wt)})
            moved_ += 1
        report["jacket_under_croptop"] = dict(near_mm=near_ * 1000, far_mm=far_ * 1000, vertices=moved_)
    # --jk-skin=near,far,ztop (metres; Body Type 2, 2026-12-08): below ztop, where the jacket lies on bare skin it
    # moves with the skin, blending to the body's own weights as --jk-under does to the crop top's. The elf's sprint
    # bends Body Type 2's belly forward through the coat-weighted front hem (335-389 vertices 24-30 mm inside at
    # z 1.21, two frames of eight); Body Type 1's hem never went in
    JK_SKIN = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-skin=")), "")
    if JK_SKIN:
        near_, far_, ztop_ = (float(x) for x in JK_SKIN.split(","))
        moved_ = 0
        for i, p in enumerate(pts):
            if p.z > ztop_:
                continue
            _, _, _, d = whole.tree.find_nearest(p)
            if d >= far_:
                continue
            k = 1.0 if d <= near_ else (far_ - d) / (far_ - near_)
            k = k * k * (3 - 2 * k)
            wb = no_head(whole.weights_at(p))
            w_j[i] = sl.finish({b: (1 - k) * w_j[i].get(b, 0) + k * wb.get(b, 0) for b in set(w_j[i]) | set(wb)})
            moved_ += 1
        report["jacket_on_skin"] = dict(near_mm=near_ * 1000, far_mm=far_ * 1000, z_top=ztop_, vertices=moved_)
    # --jk-underarm=near,far (metres; Body Type 2, 2026-12-08): round each armpit (the lowest point where a sleeve meets
    # the body pieces) the cloth follows the torso: the body's weights at its nearest point with the arm's bones taken
    # out, in full within `near`, blending out to `far`. The user in game, 1.0.0.31, elf and human, idle and running:
    # skin through the jacket at the bottom of each armhole, seen from behind. With the arm down the torso's side
    # pushes out through the underarm seam; the arm under the sleeve is masked, so cloth that follows the torso and
    # dips into the arm instead shows nothing. `near,far,skin` blends to the skin's own weights instead.
    # A dead end, not used: posed back views, skin pixels above z 1.30 over every loop (elf + human, 4 times, 5 views):
    # 2,598 without it, torso 0.04,0.09 25,612, skin 0.05,0.10 15,234. The skin there is the `Shoulders` region (30),
    # weighted half to the shoulder twist bone; the jacket now masks it (art/material.json), which takes it to 162,
    # all neck and the open front (scratchpad trials, 2026-12-08)
    JK_UA = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-underarm=")), "")
    if JK_UA and md_:
        ua_ = JK_UA.split(",")
        near_, far_ = float(ua_[0]), float(ua_[1])
        skin_ = len(ua_) > 2 and ua_[2] == "skin"
        pieces_ = json.loads(jk["md_pieces"])
        mdp = jk.data.attributes["HO_MDPiece"].data
        vp_ = {}
        for poly in jk.data.polygons:
            for v_ in poly.vertices:
                vp_.setdefault(v_, set()).add(pieces_[mdp[poly.index].value].split()[0])
        pits = []
        for sgn in (1, -1):
            seam = [i for i, ps in vp_.items() if "Sleeve" in ps and ps & {"Back", "Front"} and sgn * pts[i].x > 0]
            pits.append(min((pts[i] for i in seam), key=lambda p: p.z))
        torso_ = lambda w_: {k: v for k, v in w_.items() if not any(a in k for a in ARM)} or w_
        moved_ = 0
        for i, p in enumerate(pts):
            d = min((p - q).length for q in pits)
            if d >= far_:
                continue
            k = 1.0 if d <= near_ else (far_ - d) / (far_ - near_)
            k = k * k * (3 - 2 * k)
            wt = sl.finish(no_head(whole.weights_at(p))) if skin_ else sl.finish(torso_(no_head(whole.weights_at(p))))
            w_j[i] = sl.finish({b: (1 - k) * w_j[i].get(b, 0) + k * wt.get(b, 0) for b in set(w_j[i]) | set(wt)})
            moved_ += 1
        report["jacket_underarm_" + ("skin" if skin_ else "torso")] = dict(near_mm=near_ * 1000, far_mm=far_ * 1000, vertices=moved_,
                                               armpits=[[round(c, 3) for c in q] for q in pits])
    # --jk-thigh=share,band,zthigh (Body Type 2, 2026-12-08): the fronts' lowest `band` metres take up to `share` of
    # the thigh's weights below them (the body's at the same x, y, height zthigh), so the hem lifts a little with the
    # knee. The elf's sprint drives Body Type 2's thigh (rest z 0.83-0.86) up into the front hem (z 1.21), 24-30 mm.
    # A dead end, not used: share 0.3 raised body crossings in every loop (ELF sprint 753 -> 1,071, HUM idle 154 -> 218)
    # and 0.6 pushed the thighs 50 mm into the hem when running (w-thigh-0.3/0.6 trials)
    JK_THIGH = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--jk-thigh=")), "")
    if JK_THIGH:
        share_, band_, zth_ = (float(x) for x in JK_THIGH.split(","))
        hem_ = min(p.z for p in pts)
        moved_ = 0
        for i, p in enumerate(pts):
            if p.y <= 0.02 or p.z >= hem_ + band_:
                continue
            k = (hem_ + band_ - p.z) / band_
            k = share_ * k * k * (3 - 2 * k)
            wt = whole.weights_at(Vector((p.x, p.y, zth_)))
            w_j[i] = sl.finish({b: (1 - k) * w_j[i].get(b, 0) + k * wt.get(b, 0) for b in set(w_j[i]) | set(wt)})
            moved_ += 1
        report["jacket_thigh_share"] = dict(share=share_, band_mm=band_ * 1000, z_thigh=zth_, hem_z=round(hem_, 3), vertices=moved_)
    bind("HO_Jacket", w_j)
    j_src = sl.SkinSource(jk, weights=w_j)
    for n in ("HO_JacketMascot", "HO_Zip", "HO_JacketFur"):
        if n in bpy.data.collections["HO_Jacket"].objects:        # the MD jacket's first build has no fur (2026-11-30)
            bind(n, from_surface(ob_(n), j_src))

# ---- item 3: the boots -------------------------------------------------------------------------------------------
if "boots" in ITEMS:
    FW = sl.FootwearWeights(rig)
    for n in ("HO_BootUpper", "HO_BootSole", "HO_BootFur", "HO_BootCord", "HO_BootMascot"):
        bind(n, [sl.finish(FW(p)) for p in sl.world_verts(ob_(n))])
    w, k = rigid_each(ob_("HO_PomPoms"), FW)
    bind("HO_PomPoms", w)
    report["pom_poms_rigid_parts"] = k

report["bound"] = {n: s for n, s in done.items()}
# ---- poses: crossings against each item's own rest count ----------------------------------------------------------
if "--no-poses" not in ARGS:
    poses = sl.standard_poses(rig)
    sets = dict(top=[o.name for o in bpy.data.collections["HO_Top"].objects], jacket=[o.name for o in bpy.data.collections["HO_Jacket"].objects],
                boots=[o.name for o in bpy.data.collections["HO_Boots"].objects])
    for item in ITEMS:
        res = sl.pose_crossings(rig, [ob_(n) for n in sets[item]], poses)
        tot = {p: sum(r.get("self", {}).values()) + sum(r.get("pairs", {}).values()) for p, r in res.items()}
        worst = max(tot, key=tot.get) if tot else None
        report[f"pose_crossings_{item}"] = dict(total_by_pose=tot, worst=worst, worst_detail=res.get(worst) if worst else None)
report["seconds"] = round(time.time() - T0, 1)
out = ROOT / "projects/hello-owlie/review"
out.mkdir(parents=True, exist_ok=True)
# Body Type 1 keeps stage4-weights.json; another body writes its own (stage B's boots overwrote Body Type 1's, 2026-12-07)
_bt = body.name.split("_NKD_")[0]
(out / ("stage4-weights.json" if _bt == "HUM_F" else f"stage4-weights-{_bt}.json")).write_text(json.dumps(report, indent=1, default=str) + "\n", encoding="utf-8")
for k, v in report.items():
    print(f"OUT {k}: {json.dumps(v, default=str)[:900]}")
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", bpy.data.filepath)
