"""Harlequin Body Type 2 (HUM_M): the Finery's monocle, Larian's HUM_M_CLT_Headwear_Monocle changed as little as possible.

The user (2026-12-10) dropped the coat and the hat for Body Type 2's Finery: "go with the monocle only". Route: cut from a
real game garment (AGENTS.md, "Building a garment piece"): Larian's HUM_M_CLT_Headwear_Monocle, the monocle NPCs wear in
the Headwear slot (projects/harlequin/review/bt2/vanilla-monocles/monocles.json). No new geometry; Larian's vertices are
only moved.

Objects (collection HQM_Monocle), on the workbench's Armature:
  HQM_Monocle        the rim: ring, two beads and the cord lug (HUM_M_CLT_Headwear_Monocle_Mesh), Head_M
  HQM_Monocle_Lens   the glass (..._Glass_Mesh), Head_M; exported as its own mesh, drawn as glass (glass_suffix _Lens)
  HQM_MonocleCord    the cord (..._Rope_Mesh): 336 small twisted-strand cards, Head_M / Neck_M / Chest_M
  HQM_MonocleKnot    the knot at the cord's foot (..._Knot_Mesh)
  HQM_MonocleEnd     the free end below the knot (..._Rope_End_Mesh)
and Larian's five exactly as they ship, the baseline for every check, as ref_Larian_Monocle* in collection
ref_HQM_Monocle (excluded from the view layer, never exported).

Kept of Larian's: every vertex, face, custom (split) normal and skin weight. Changed:
- UVs of the cord only: Larian draws each card with the whole of the rope's own texture (every card's UVs are the
  0-1 square). This item has one material for all but the glass, so each card's square is placed, scaled and unrotated,
  into one free tile of the monocle's own atlas (CORD_TILE, left of the rim's islands, which start at u 0.228). Every
  card still shows the whole tile; tools/texture_harlequin_m_monocle.py paints one strand segment there.
- The seat (--step=seat): one rigid move of rim and lens for every head (tools/seat_harlequin_m_monocle.py, seat.json);
  the cord's top follows the lug, the rest of the cord hangs from it (moved by the lug's own move, not tilted).
- The cord's route (--step=cord): only where it would cross our suit or the body: its lower part moved outward
  (reroute(); --out, --fwd, --from in mm).

  tools\\bin\\blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/create_harlequin_m_monocle.py -- --step=import|seat|cord [--save] [--json=<file>]

--step=import starts again from Larian's file (and so undoes the seat and the cord); --step=seat starts from the ref
copies (undoes the cord); --step=cord seats again from the ref copies, then reroutes the cord.
The lens gets one hidden vertex weighted 2/255 to Neck_M (a mesh on one bone loses its weights in Divine and the game
leaves it at rest: references/accessories.md §5): the lens's edge vertex deepest inside the rim's ring.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

MM = 0.001
SRC = ROOT / "reference/game/vanilla/monocles/HUM_M_CLT_Headwear_Monocle/HUM_M_CLT_Headwear_Monocle.gltf"
STEM = "HUM_M_CLT_Headwear_Monocle"
PARTS = {  # ours: Larian's mesh
    "HQM_Monocle": STEM + "_Mesh",
    "HQM_Monocle_Lens": STEM + "_Glass_Mesh",
    "HQM_MonocleCord": STEM + "_Rope_Mesh",
    "HQM_MonocleKnot": STEM + "_Knot_Mesh",
    "HQM_MonocleEnd": STEM + "_Rope_End_Mesh",
}
REF = {k: k.replace("HQM_", "ref_Larian_") for k in PARTS}
COLL, REF_COLL = "HQM_Monocle", "ref_HQM_Monocle"
MAT, GLASS_MAT = "HQM_Monocle", "HQM_MonocleGlass"
CORD_TILE = ((0.020, 0.300), (0.200, 0.980))      # (u0, v0), (u1, v1) [mine]: free of the rim, knot and end islands
SECOND = ("Neck_M", 2 / 255)                       # as the Y2K lenses (tools/skin_y2k_accessories.py)
SEAT = ROOT / "projects/harlequin/review/bt2/monocle-r1/seat.json"


def remove(name):
    if name in bpy.data.objects:
        o = bpy.data.objects[name]
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)


def collection(name, excluded=False):
    if name not in bpy.data.collections:
        bpy.context.scene.collection.children.link(bpy.data.collections.new(name))
    if excluded:
        bpy.context.view_layer.layer_collection.children[name].exclude = True
        bpy.data.collections[name].hide_render = True
    return bpy.data.collections[name]


def material(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)


def place_cord_uvs(me, report):
    """Each card's 0-1 square into CORD_TILE (scaled and moved only). Reports which UV axis runs along the cards."""
    (u0, v0), (u1, v1) = CORD_TILE
    uv = me.uv_layers[0].data
    arr = np.array([d.uv[:] for d in uv])
    assert arr.min() > -1e-4 and arr.max() < 1 + 1e-4, "the cord's UVs are not the 0-1 square"
    arr[:, 0] = u0 + arr[:, 0] * (u1 - u0)
    arr[:, 1] = v0 + arr[:, 1] * (v1 - v0)
    uv.foreach_set("uv", arr.reshape(-1))
    report["cord_uv_tile"] = dict(u=[u0, u1], v=[v0, v1], note="each card's 0-1 square, scaled and moved")


def card_axes(o):
    """Per card (each 4-vertex part), its length along the cord and across, and which UV axis runs along it."""
    me = o.data
    uv = me.uv_layers[0].data
    along_u = along_v = 0
    lengths = []
    for p in me.polygons:
        li = list(p.loop_indices)
        P = [o.matrix_world @ me.vertices[me.loops[k].vertex_index].co for k in li]
        U = [Vector(uv[k].uv) for k in li]
        e1, e2 = P[1] - P[0], P[2] - P[0]
        d1, d2 = U[1] - U[0], U[2] - U[0]
        det = d1.x * d2.y - d2.x * d1.y
        if abs(det) < 1e-12:
            continue
        du = (e1 * d2.y - e2 * d1.y) / det            # dP/du
        dv = (e2 * d1.x - e1 * d2.x) / det            # dP/dv
        lengths.append((du.length, dv.length))
        if du.length > dv.length:
            along_u += 1
        else:
            along_v += 1
    L = np.array(lengths)
    return dict(triangles_long_in_u=along_u, triangles_long_in_v=along_v,
                card_mm_u=round(float(np.median(L[:, 0])) / MM, 2), card_mm_v=round(float(np.median(L[:, 1])) / MM, 2))


def import_monocle(rig, report):
    for name in list(PARTS) + list(REF.values()):
        remove(name)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SRC))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    diffs = sorted(((arm.matrix_world @ b.head_local - rig.matrix_world @ rig.data.bones[b.name].head_local).length, b.name)
                   for b in arm.data.bones if b.name in rig.data.bones)
    report["bind_vs_workbench_rest"] = dict(bones=len(diffs), largest_mm=round(diffs[-1][0] / MM, 3), bone=diffs[-1][1])
    by_name = {o.name: o for o in new if o.type == "MESH"}
    coll, ref_coll = collection(COLL), collection(REF_COLL)
    mats = {"glass": material(GLASS_MAT), "main": material(MAT)}
    report["parts"] = {}
    for ours, larian in PARTS.items():
        o = by_name[larian]
        mw = o.matrix_world.copy()
        o.parent = rig
        o.matrix_world = mw
        o.matrix_parent_inverse.identity()
        for m in list(o.modifiers):
            o.modifiers.remove(m)
        o.modifiers.new("Armature", "ARMATURE").object = rig
        missing = [g.name for g in o.vertex_groups if g.name not in rig.data.bones]
        assert not missing, f"{larian}: bones not in the workbench rig: {missing}"
        used = {g.group for v in o.data.vertices for g in v.groups if g.weight > 0}
        for g in [g for g in o.vertex_groups if g.index not in used]:
            o.vertex_groups.remove(g)
        me = o.data
        me.materials.clear()
        me.materials.append(mats["glass" if ours.endswith("_Lens") else "main"])
        o.name, me.name = ours, ours
        o["base"] = larian
        o["source"] = str(SRC.relative_to(ROOT)).replace("\\", "/")
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        if ours == "HQM_MonocleCord":
            report["cord_cards"] = card_axes(o)
            place_cord_uvs(me, report)
        ref = o.copy()
        ref.data = me.copy()
        ref.name = ref.data.name = REF[ours]
        ref["note"] = "Larian's monocle part exactly as it ships (cord UVs placed in the tile): the baseline. Do not edit."
        ref_coll.objects.link(ref)
        P = np.array([tuple(mw @ v.co) for v in me.vertices])
        report["parts"][ours] = dict(larian=larian, vertices=len(me.vertices),
                                     triangles=sum(len(p.vertices) - 2 for p in me.polygons),
                                     bones=[g.name for g in o.vertex_groups], uv=[u.name for u in me.uv_layers],
                                     custom_normals=bool(me.has_custom_normals),
                                     size_mm=[round(float(v) / MM, 1) for v in P.max(0) - P.min(0)])
    for o in new:                                          # the importer's armature and bone-shape spheres
        if o.type != "MESH" or o.name not in PARTS:
            d, kind = o.data, o.type
            bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0:
                (bpy.data.armatures if kind == "ARMATURE" else bpy.data.meshes).remove(d)
    collection(REF_COLL, excluded=True)
    lens_second_bone(report)


def lens_second_bone(report):
    """One lens edge vertex, the one deepest inside the rim, takes SECOND's weight (references/accessories.md §5)."""
    lens, rim = bpy.data.objects["HQM_Monocle_Lens"], bpy.data.objects["HQM_Monocle"]
    LV = [lens.matrix_world @ v.co for v in lens.data.vertices]
    RV, RF = ml.world_mesh(rim, True)
    t = BVHTree.FromPolygons(RV, RF, all_triangles=True)
    edges = {}
    for p in lens.data.polygons:
        for k in p.edge_keys:
            edges[k] = edges.get(k, 0) + 1
    rimmed = sorted({i for k, n in edges.items() if n == 1 for i in k})
    best = None
    for i in rimmed:
        q, n, _, d = t.find_nearest(LV[i], 0.01)
        if q is not None and (LV[i] - q).dot(n) < 0 and (best is None or d > best[1]):
            best = (i, d)
    assert best is not None and best[1] > 0.0002, "no lens edge vertex lies inside the rim"
    i = best[0]
    g2 = lens.vertex_groups.get(SECOND[0]) or lens.vertex_groups.new(name=SECOND[0])
    lens.vertex_groups["Head_M"].add([i], 1 - SECOND[1], "REPLACE")
    g2.add([i], SECOND[1], "REPLACE")
    report["lens_second_bone"] = dict(vertex=i, bone=SECOND[0], weight=round(SECOND[1], 4),
                                      inside_rim_mm=round(best[1] / MM, 2), edge_vertices=len(rimmed))


# ---- the seat ------------------------------------------------------------------------------------------------------
def seat_matrix(seat, centre):
    dx, dy, dz = seat["offset_mm"]
    R = (Matrix.Rotation(math.radians(seat["yaw_deg"]), 4, "Z") @ Matrix.Rotation(math.radians(seat["pitch_deg"]), 4, "X"))
    c = Vector(centre)
    return Matrix.Translation(c + Vector((dx, dy, dz)) * MM) @ R @ Matrix.Translation(-c)


def step_seat(report):
    seat = json.loads(SEAT.read_text(encoding="utf-8"))
    s = seat["seat"]
    centre = seat["lens_centre_m"]
    M = seat_matrix(s, centre)
    report["seat"] = s
    rim_ref = bpy.data.objects[REF["HQM_Monocle"]]
    for ours in ("HQM_Monocle", "HQM_Monocle_Lens"):
        o, ref = bpy.data.objects[ours], bpy.data.objects[REF[ours]]
        inv = o.matrix_world.inverted()
        for v, r in zip(o.data.vertices, ref.data.vertices):
            v.co = inv @ (M @ (ref.matrix_world @ r.co))
        o.data.update()
    # the lug: the rim's part farthest from the lens centre (Larian's lug at the temple), its centre
    RP = np.array([tuple(rim_ref.matrix_world @ v.co) for v in rim_ref.data.vertices])
    far = np.linalg.norm((RP - np.array(centre))[:, [0, 2]], axis=1)
    lug = RP[far > np.percentile(far, 97)].mean(0)
    lug_move = np.array(M @ Vector(lug)) - lug
    report["lug_m"] = [round(float(v), 4) for v in lug]
    report["lug_move_mm"] = [round(float(v) / MM, 2) for v in lug_move]
    # the cord: its top TOP_MM of length follows the rim (the move and the tilt), the rest hangs: moved by the lug's move
    TOP_MM = 15.0                                         # [mine]: about the loop round the lug
    for ours in ("HQM_MonocleCord", "HQM_MonocleKnot", "HQM_MonocleEnd"):
        o, ref = bpy.data.objects[ours], bpy.data.objects[REF[ours]]
        inv = o.matrix_world.inverted()
        for v, r in zip(o.data.vertices, ref.data.vertices):
            p = ref.matrix_world @ r.co
            depth = (lug[2] - p.z) / MM                   # mm below the lug
            w = 1.0 if depth <= 0 else max(0.0, 1.0 - depth / TOP_MM)
            w = w * w * (3 - 2 * w)
            rigid = M @ p
            hang = p + Vector(lug_move)
            v.co = inv @ (rigid * w + hang * (1 - w))
        o.data.update()
    lens_second_bone(report)


# ---- the cord's route ----------------------------------------------------------------------------------------------
OUT_MM = 0.0          # the foot's move outward (-x, away from the jabot); set from the pose check (--out=<mm>)
FWD_MM = 0.0          # and forward (+y) (--fwd=<mm>)
FROM_Z_MM = 60.0      # the move fades in over the cord's lowest FROM_Z_MM of height above its foot (--from=<mm>)


def reroute(report, opt):
    """The cord's lower part moved outward (and forward) by one smooth field over its rest height: 0 above FROM_Z_MM over
    the foot, the full move at the foot (smoothstep), each vertex by the field at its own height, so the strands' cards
    stay together; the knot and the free end by the foot's move. Every vertex keeps its Larian weights: its place along
    the cord does not change. Reports the cord's length before and after (its centre line by height)."""
    out_mm = float(opt.get("out", OUT_MM))
    fwd_mm = float(opt.get("fwd", FWD_MM))
    from_mm = float(opt.get("from", FROM_Z_MM))
    cord = bpy.data.objects["HQM_MonocleCord"]
    P = np.array([tuple(cord.matrix_world @ v.co) for v in cord.data.vertices])
    foot = P[:, 2].min()
    move = np.array([-out_mm, fwd_mm, 0.0]) * MM

    def field(z):
        w = np.clip(1.0 - (z - foot) / (from_mm * MM), 0.0, 1.0)
        return (w * w * (3 - 2 * w))[:, None] * move

    def length(Q):
        z = Q[:, 2]
        edges = np.linspace(z.min(), z.max(), 41)
        c = np.array([Q[(z >= a) & (z <= b)].mean(0) for a, b in zip(edges[:-1], edges[1:]) if ((z >= a) & (z <= b)).any()])
        return float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
    before = length(P)
    for name in ("HQM_MonocleCord", "HQM_MonocleKnot", "HQM_MonocleEnd"):
        o = bpy.data.objects[name]
        inv = o.matrix_world.inverted()
        Q = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        D = field(Q[:, 2]) if name == "HQM_MonocleCord" else np.tile(move, (len(Q), 1))
        for v, q in zip(o.data.vertices, Q + D):
            v.co = inv @ Vector(q)
        o.data.update()
    after = length(np.array([tuple(cord.matrix_world @ v.co) for v in cord.data.vertices]))
    report["cord_route"] = dict(out_mm=out_mm, fwd_mm=fwd_mm, fades_over_mm=from_mm, foot_z=round(float(foot), 4),
                                length_mm=[round(before / MM, 1), round(after / MM, 1)],
                                note="centre line by height, 40 bands; Larian's weights kept per vertex")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = dict(a[2:].split("=", 1) for a in args if a.startswith("--") and "=" in a)
    step = opt.get("step", "import")
    out = Path(opt.get("json", ROOT / f"projects/harlequin/review/bt2/monocle-r1/create-{step}.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    report = dict(step=step, source=str(SRC.relative_to(ROOT)).replace("\\", "/"))
    if step == "import":
        import_monocle(rig, report)
    elif step == "seat":
        step_seat(report)
    elif step == "cord":                                  # the seat again, then the cord's route: idempotent
        step_seat(report)
        reroute(report, opt)
    else:
        raise SystemExit(f"--step {step}: import, seat or cord")
    bpy.context.view_layer.update()
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("OUT", json.dumps(report, indent=1))
    print("WROTE", out)
    if "--save" in args:
        bpy.ops.wm.save_mainfile()
        print("SAVED")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    main()
