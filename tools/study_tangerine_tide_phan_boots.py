"""Study of the example boot (Phantom of Ruins, HUM_F_Phan_Boots, by Obscen1ty) for the Tangerine Tide boots v2: the
user (2026-12-12) said its size and structure are right for us, and that we study it and craft our own, not copy it.

The example is read into the open file's memory only (a scratch import; this script never saves) and measured as an
object with tools/boot_measure.py. Writes numbers only (no mesh) to projects/tangerine-tide-boots/review/phan-study.json
and a few renders of the example to reference/game/tangerine-tide/boots-route/ (git-ignored, beside the mod's asset).

  tools\\bin\\blender.cmd --background reference/game/workbench/tangerine-tide-boots.blend --python-exit-code 1
      --python tools/study_tangerine_tide_phan_boots.py
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/catalog"))
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import boot_measure as bm_  # noqa: E402
import meshlib as ml  # noqa: E402

DAE = ROOT / "reference/game/mods-gltf/obsc_phantom_of_ruins/HUM_F_Phan_Boots.dae"
OUT_JSON = ROOT / "projects/tangerine-tide-boots/review/phan-study.json"
RENDERS = ROOT / "reference/game/tangerine-tide/boots-route"
ROLE = {"HUM_F_Phan_Boots_Mesh_1": "inner", "HUM_F_Phan_Boots_Mesh_2": "sole", "HUM_F_Phan_Boots_Mesh_3": "shaft",
        "HUM_F_Phan_Boots_Mesh_4": "tread", "HUM_F_Phan_Boots_Mesh_5": "laces"}
WHAT = {"inner": "inner boot: vamp, toe cap, tongue and lining in one sheet, rising above the shaft as a collar",
        "sole": "platform sole with the heel raised in it (one solid)", "shaft": "quarters: the shaft, a closed shell over the inner boot, wrapping the back, open at the front for lacing",
        "tread": "lug blocks under the sole", "laces": "laces, eyelet rings, bow (not studied: our boot has none)"}


def read_example():
    """The example's meshes in the workbench frame: game (x, y, z) from the catalogue's reader -> (-x, -z, y)."""
    from convert import parse_dae
    out = {}
    for m in parse_dae(DAE):
        P = np.asarray(m["positions"], float)
        V = np.stack([-P[:, 0], -P[:, 2], P[:, 1]], 1)
        T = np.asarray(m["tris"])[:, [0, 2, 1]]
        me = bpy.data.meshes.new("study_" + ROLE[m["name"]])
        me.from_pydata([tuple(v) for v in V], [], [tuple(int(i) for i in t) for t in T])
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6)
        b.to_mesh(me)
        b.free()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        out[ROLE[m["name"]]] = ob
    return out


def arrays(obs, roles, side=1):
    Vs, Es, n = [], [], 0
    for r in roles:
        V, E = bm_.mesh_arrays(obs[r], select=lambda V: V[:, 0] * side > 0)
        Vs.append(V)
        Es.append(E + n)
        n += len(V)
    return np.concatenate(Vs), np.concatenate(Es)


def main():
    rep = {"what": "the example boot measured as an object (her left boot, x > 0); metres in the workbench frame are given in cm "
                   "or mm as named; ground z 0; numbers [measured] unless marked", "source": "HUM_F_Phan_Boots (Phantom of Ruins, Obscen1ty), study only"}
    obs = read_example()
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    BV, BF = ml.world_mesh(body, True)
    code = ml.body_region_codes(body)
    bvn = np.array([tuple(v) for v in BV])
    feet_top = float(bvn[np.abs(code - 150) <= 2][:, 2].max())
    # parts
    parts = {}
    for r, o in obs.items():
        V, E = bm_.mesh_arrays(o, select=lambda V: V[:, 0] > 0)
        tris = sum(1 for p in o.data.polygons if np.mean([o.data.vertices[i].co.x for i in p.vertices]) > 0)
        Vl = V[np.unique(E)] if len(E) else V[V[:, 0] > 0]
        parts[r] = dict(what=WHAT[r], triangles_left=tris, triangles_pair=len(o.data.polygons),
                        z_cm=[round(float(Vl[:, 2].min()) * 100, 2), round(float(Vl[:, 2].max()) * 100, 2)],
                        y_cm=[round(float(Vl[:, 1].min()) * 100, 2), round(float(Vl[:, 1].max()) * 100, 2)],
                        x_cm=[round(float(Vl[:, 0].min()) * 100, 2), round(float(Vl[:, 0].max()) * 100, 2)])
    rep["parts"] = parts
    # layers: from outside in, along level rays toward the leg's middle, at several heights and sides
    trees = {r: BVHTree.FromPolygons([tuple(v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for r, o in obs.items() if r != "laces"}
    leg_tree = BVHTree.FromPolygons([tuple(v) for v in BV], BF, all_triangles=True)
    VL, EL = arrays(obs, ["inner"])
    layers = []
    for zc in (12, 15, 18, 21, 24, 26):
        z = zc / 100
        rg = bm_.ring(VL, EL, z)
        if rg is None:
            continue
        c = Vector((rg["centre_cm"][0] / 100, rg["centre_cm"][1] / 100, z))
        for nm, a in (("front", 0), ("outer", 90), ("back", 180), ("inner", 270)):
            d = Vector((math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
            o = c + d * 0.2
            hits = []
            for r, t in list(trees.items()) + [("leg", leg_tree)]:
                p = o.copy()
                for _ in range(4):
                    h = t.ray_cast(p, -d, 0.4)
                    if h[0] is None or (h[0] - c).dot(d) < 0:
                        break
                    hits.append((round((h[0] - c).dot(d) * 1000, 1), r))
                    p = h[0] - d * 1e-5
            hits.sort(reverse=True)
            layers.append(dict(z_cm=zc, side=nm, hits_mm_from_centre_outside_in=hits))
    rep["layers"] = layers
    # shell spacing of the shaft: from each outer vertex inward along its normal to the next surface
    sh = obs["shaft"]
    gaps = []
    for v in sh.data.vertices:
        if v.co.x <= 0:
            continue
        h = trees["shaft"].ray_cast(v.co - v.normal * 1e-5, -v.normal, 0.006)
        if h[0] is not None:
            gaps.append((h[0] - v.co).length * 1000)
    rep["shaft_shell_mm"] = dict(median=round(float(np.median(gaps)), 2), p10=round(float(np.percentile(gaps, 10)), 2),
                                 p90=round(float(np.percentile(gaps, 90)), 2), share_with_back=round(len(gaps) / sum(1 for v in sh.data.vertices if v.co.x > 0), 3))
    # ring tables: the upper's outer envelope (shaft + inner), the lining (inner alone), the leg; every cm
    VU, EU = arrays(obs, ["shaft", "inner"])
    VS, ES = arrays(obs, ["shaft"])
    legV = bvn
    legE = np.array([(f[i], f[(i + 1) % 3]) for f in BF for i in range(3)])
    legE = legE[(legV[legE[:, 0], 0] > 0.02) & (legV[legE[:, 1], 0] > 0.02)]
    rings, lining, legs, gap_rows = [], [], [], []
    for zc in range(1, 28):
        z = zc / 100
        ru = bm_.ring(VU, EU, z)
        rl = bm_.ring(VL, EL, z)
        if ru:
            rings.append(ru)
        if rl:
            lining.append(rl)
            rg = bm_.ring(legV, legE, z, centre=(rl["centre_cm"][0] / 100, rl["centre_cm"][1] / 100))
            if rg:
                legs.append(rg)
                g = {a: (rl["radii_mm"][a] - rg["radii_mm"][a]) if rl["radii_mm"][a] and rg["radii_mm"][a] else None for a in rl["radii_mm"]}
                vals = [v for v in g.values() if v is not None]
                gap_rows.append(dict(z_cm=zc, lining_to_leg_mm=dict(min=round(min(vals), 1), max=round(max(vals), 1),
                                                                     front=g["0"], outer=g["90"], back=g["180"], inner=g["270"]),
                                     leg_hidden_here=bool(z <= feet_top)))
    rep["rings_upper_outer"] = rings
    rep["rings_lining"] = lining
    rep["rings_leg"] = legs
    rep["gap_lining_to_leg"] = gap_rows
    rep["feet_region_top_cm"] = round(feet_top * 100, 2)
    # top edge
    zt = parts["shaft"]["z_cm"][1] / 100
    rt = bm_.ring(VS, ES, zt - 0.002)
    rli = bm_.ring(VL, EL, zt - 0.002)
    rleg = bm_.ring(legV, legE, zt - 0.002, centre=(rli["centre_cm"][0] / 100, rli["centre_cm"][1] / 100))
    rep["top_edge"] = dict(shaft_top_cm=parts["shaft"]["z_cm"][1], collar_top_cm=parts["inner"]["z_cm"][1],
                           collar_above_shaft_mm=round((parts["inner"]["z_cm"][1] - parts["shaft"]["z_cm"][1]) * 10, 1),
                           shaft_ring=rt, lining_gap_to_leg_mm={a: round(rli["radii_mm"][a] - rleg["radii_mm"][a], 1) for a in ("0", "90", "180", "270")},
                           shaft_over_lining_mm={a: round(rt["radii_mm"][a] - rli["radii_mm"][a], 1) for a in ("0", "90", "180", "270")})
    # silhouettes (all but the laces)
    VB, EB = arrays(obs, ["shaft", "inner", "sole", "tread"])
    zs = np.arange(0.001, 0.2705, 0.002)
    ys = np.arange(-0.135, 0.165, 0.005)
    xs = np.arange(0.04, 0.17, 0.002)
    rep["side_silhouette_mm"] = bm_.side_silhouette(VB, EB, zs, ys)
    rep["front_silhouette_mm"] = bm_.front_silhouette(VB, EB, zs, xs)
    # the top line of the upper alone along the foot's middle (x at the foot's centre), and the toe
    cx_foot = float((VU[:, 0].min() + VU[:, 0].max()) / 2)
    P = bm_.cut(VU, EU, 0, cx_foot)
    tl = []
    for y in np.arange(-0.13, 0.17, 0.005):
        m = np.abs(P[:, 1] - y) < 0.0025
        if m.any():
            tl.append([round(y * 1000), round(float(P[m, 2].max()) * 1000, 1)])
    tip = float(VB[:, 1].max())
    up_tip = float(VU[:, 1].max())
    PT = bm_.cut(VU, EU, 1, up_tip - 0.03)
    rep["toe"] = dict(foot_centre_x_cm=round(cx_foot * 100, 2), upper_tip_y_cm=round(up_tip * 100, 2), boot_tip_y_cm=round(tip * 100, 2),
                      toe_box_top_cm_3cm_behind_upper_tip=round(float(PT[:, 2].max()) * 100, 2),
                      toe_box_width_cm_3cm_behind=round(float(PT[:, 0].max() - PT[:, 0].min()) * 100, 2),
                      top_line_on_foot_middle_y_z_mm=tl, bare_toes_y_cm=round(float(bvn[(np.abs(code - 150) <= 2) & (bvn[:, 0] > 0)][:, 1].max()) * 100, 2))
    # the sole: plan outline, thickness at the ball and heel, welt, the tread lugs, the heel
    VSo, ESo = arrays(obs, ["sole"])
    VT, ET = arrays(obs, ["tread"])
    plan = []
    for y in np.arange(-0.135, 0.165, 0.005):
        Q = bm_.cut(VSo, ESo, 1, y)
        R = bm_.cut(VU, EU, 1, y)
        if len(Q):
            ztop = float(Q[:, 2].max())
            Rb = R[np.abs(R[:, 2] - (ztop + 0.004)) < 0.004] if len(R) else R
            plan.append(dict(y_mm=round(y * 1000), sole_x_mm=[round(float(Q[:, 0].min()) * 1000, 1), round(float(Q[:, 0].max()) * 1000, 1)],
                             sole_top_mm=round(ztop * 1000, 1), sole_bottom_mm=round(float(Q[:, 2].min()) * 1000, 1),
                             upper_x_mm_just_over_sole=[round(float(Rb[:, 0].min()) * 1000, 1), round(float(Rb[:, 0].max()) * 1000, 1)] if len(Rb) else None))
    rep["sole_plan"] = plan
    PC = bm_.cut(VSo, ESo, 0, cx_foot)
    PTc = bm_.cut(VT, ET, 0, cx_foot)

    def at_y(Pp, y, f, w=0.004):
        m = np.abs(Pp[:, 1] - y) < w
        if not m.any() and w < 0.02:
            return at_y(Pp, y, f, w * 2)
        return float(f(Pp[m, 2])) if m.any() else None
    prof = []
    for y in np.arange(-0.13, 0.165, 0.005):
        prof.append([round(y * 1000), *(round(v * 1000, 1) if v is not None else None for v in
                                        (at_y(PC, y, np.max), at_y(PC, y, np.min), at_y(PTc, y, np.min)))])
    rep["sole_profile_mid_y_top_bottom_treadbottom_mm"] = prof
    mm = lambda v: None if v is None else round(v * 1000, 1)          # noqa: E731
    ball_y, heel_y = 0.07, -0.085                                       # [mine]: the ball under Toes_L's head (y 6.5), the heel's middle
    lugs = []
    me = obs["tread"].data
    b = bmesh.new()
    b.from_mesh(me)
    b.verts.ensure_lookup_table()
    seen = set()
    for v in b.verts:
        if v.index in seen or v.co.x <= 0:
            continue
        st, comp = [v], []
        seen.add(v.index)
        while st:
            a = st.pop()
            comp.append(a.co.copy())
            for e in a.link_edges:
                o = e.other_vert(a)
                if o.index not in seen:
                    seen.add(o.index)
                    st.append(o)
        C = np.array([tuple(c) for c in comp])
        lugs.append(dict(y_mm=[round(float(C[:, 1].min()) * 1000), round(float(C[:, 1].max()) * 1000)],
                         x_mm=[round(float(C[:, 0].min()) * 1000), round(float(C[:, 0].max()) * 1000)],
                         z_mm=[round(float(C[:, 2].min()) * 1000, 1), round(float(C[:, 2].max()) * 1000, 1)]))
    b.free()
    lugs.sort(key=lambda d: d["y_mm"][0])
    low = np.concatenate([VSo, VT])
    hl = low[(low[:, 2] < 0.012) & (low[:, 1] < -0.02)]
    fl = low[(low[:, 2] < 0.012) & (low[:, 1] > 0.02)]
    rep["sole"] = dict(ball_y_mm=ball_y * 1000, heel_y_mm=heel_y * 1000,
                       top_at_ball_mm=mm(at_y(PC, ball_y, np.max)), top_at_heel_mm=mm(at_y(PC, heel_y, np.max)),
                       platform_bottom_at_ball_mm=mm(at_y(PC, ball_y, np.min)), platform_bottom_at_heel_mm=mm(at_y(PC, heel_y, np.min)),
                       tread_bottom_at_ball_mm=mm(at_y(PTc, ball_y, np.min)), tread_bottom_at_heel_mm=mm(at_y(PTc, heel_y, np.min)),
                       lowest_point_mm=round(float(low[:, 2].min()) * 1000, 2), lugs=lugs, lug_count=len(lugs),
                       ground_contact_heel_mm=dict(y=[round(float(hl[:, 1].min()) * 1000), round(float(hl[:, 1].max()) * 1000)],
                                                   x=[round(float(hl[:, 0].min()) * 1000), round(float(hl[:, 0].max()) * 1000)]) if len(hl) else None,
                       ground_contact_fore_mm=dict(y=[round(float(fl[:, 1].min()) * 1000), round(float(fl[:, 1].max()) * 1000)],
                                                   x=[round(float(fl[:, 0].min()) * 1000), round(float(fl[:, 0].max()) * 1000)]) if len(fl) else None,
                       length_mm=round(float(VSo[:, 1].max() - VSo[:, 1].min()) * 1000, 1), width_mm=round(float(VSo[:, 0].max() - VSo[:, 0].min()) * 1000, 1))
    rep["size"] = dict(height_mm=round(float(VB[:, 2].max()) * 1000, 1), length_mm=round(float(VB[:, 1].max() - VB[:, 1].min()) * 1000, 1),
                       width_mm=round(float(VB[:, 0].max() - VB[:, 0].min()) * 1000, 1),
                       y_mm=[round(float(VB[:, 1].min()) * 1000, 1), round(float(VB[:, 1].max()) * 1000, 1)],
                       x_mm=[round(float(VB[:, 0].min()) * 1000, 1), round(float(VB[:, 0].max()) * 1000, 1)])
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print("OUT wrote", OUT_JSON)
    # renders of the example (git-ignored place only)
    RENDERS.mkdir(parents=True, exist_ok=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sh_ = sc.display.shading
    sh_.light, sh_.color_type, sh_.show_cavity = "STUDIO", "MATERIAL", True
    cols = {"inner": (0.9, 0.5, 0.6), "sole": (0.4, 0.5, 0.9), "shaft": (0.6, 0.85, 0.4), "tread": (0.85, 0.4, 0.85), "laces": (0.3, 0.85, 0.8)}
    for r, o in obs.items():
        m = bpy.data.materials.new("study_" + r)
        m.diffuse_color = (*cols[r], 1)
        o.data.materials.append(m)
    cam = bpy.data.objects.new("study_cam", bpy.data.cameras.new("study_cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.type = "ORTHO"
    sc.render.resolution_x = sc.render.resolution_y = 800
    keep = set(obs.values())
    for name, d, hide_laces in (("example_outer", (1, 0, 0), False), ("example_front", (0, 1, 0.05), False), ("example_34_nolaces", (0.8, 1, 0.3), True),
                                ("example_back", (0, -1, 0.05), False)):
        for o in sc.objects:
            if o.type == "MESH":
                o.hide_render = not (o in keep and not (hide_laces and o is obs["laces"])) and o is not body
        d = Vector(d).normalized()
        cam.location = Vector((0.10, 0.0, 0.14)) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = 0.34
        sc.render.filepath = str(RENDERS / f"{name}.png")
        bpy.ops.render.render(write_still=True)


main()
