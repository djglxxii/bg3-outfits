"""Harlequin Body Type 2 (HUM_M) EXPLORATION MOCK-UP (2026-12-10): Larian's Lady Whitburn coat
(HUM_M_CLT_MiddleClass_Body_A_2) with Magpie Davys's jabot (HUM_M_CLT_MiddleClass_Body_A_1), worn over our trousers and
riding boots, in two coat lengths. Not a build: nothing here feeds outfit.py.

  blender.cmd --background reference/game/workbench/harlequin-m.blend --python-exit-code 1
      --python tools/whitburn_mock_build.py

Opens the workbench read-only and saves the scene to reference/game/workbench/harlequin-m-whitburn.blend (never over
harlequin-m.blend). Writes the parts map to reference/game/harlequin-bt2/whitburn-coat/parts.json.

Parts: Whitburn's mesh has no textures, so its parts are named by island (connected vertices, numbered in vertex
order), checked by eye on solo renders of each island. The jabot is the 563-vertex island of Davys's mesh.

Lengthening [the hem heights are mine, the user said only "lower the length"]: the coat-skirt islands (outer shell
below the belt, lining, front edges, side-slit edges, hem bindings, back vent) are cut with extra horizontal rows in a
band between Z_LOW and Z_TOP, then everything below Z_TOP is lowered by DROP * ramp(z) (0 at Z_TOP, 1 at and below
Z_LOW): the hem keeps its curve and moves down rigidly, the band stretches. Each vertex also moves outward by the
skirt's own flare (dr/dz fitted per 10-degree sector round the hips), so the surface continues in its own direction.
Every vertex keeps its own skin weights (new row vertices get interpolated ones), so the new hem rows carry the old
hem rows' bones (Hip twist + Root).
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "reference/game/vanilla/ftcc-cravat"
OUT_BLEND = ROOT / "reference/game/workbench/harlequin-m-whitburn.blend"
PARTS_JSON = ROOT / "reference/game/harlequin-bt2/whitburn-coat/parts.json"
assert bpy.data.filepath.endswith("harlequin-m.blend"), bpy.data.filepath
HEM0 = 0.666                                  # Whitburn's hem, lowest point (m)
LENGTHS = {"orig": HEM0, "knee": 0.50, "calf": 0.33}   # target lowest hem point [mine]; orig = Whitburn's, baseline
Z_TOP, Z_LOW = 1.08, 0.86                     # stretch band: under the belt, above the highest hem point (0.852)
ROW = 0.035                                   # row spacing after the stretch (m) [mine]

# island -> part (Whitburn main mesh, islands numbered by lowest vertex index)
P = {}
def put(part, ids):
    for i in ids:
        P[i] = part
put("coat_shell", [89, 92, 91, 90])
put("coat_vent_underlap", [155])
put("coat_lining", [156, 158])
put("back_yoke", [53])
put("back_yoke_binding", [54, 55, 56])
put("shoulder_flap", [29, 41])
put("shoulder_flap_trim", [30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52])
put("sleeve", [133, 135, 134, 136])
put("cuff", [19, 24])
put("cuff_binding", [20, 21, 22, 23, 25, 26, 27, 28])
put("cuff_button", list(range(72, 88)))
put("lapel", [105, 125])
put("collar", [106, 126, 93])
put("lapel_binding", [99, 100, 107, 108, 102, 119, 120, 127, 128, 122, 109, 129, 104, 124, 101, 121, 110, 130, 111, 131])
put("front_edge_binding", [103, 123, 112, 132, 94, 113, 160, 167])
put("side_slit_binding", [95, 96, 114, 115, 161, 162, 168, 169])
put("hem_binding", [97, 98, 116, 118, 163, 164, 170, 172])
put("vent_binding", [117, 171, 178, 179])
put("waistcoat", [62, 64, 147, 149])
put("waistcoat_binding", [63, 66, 65, 67, 68, 69, 70, 71, 148, 150, 151, 152, 153, 154])
put("waistcoat_button", list(range(0, 14)) + [177])
put("shirt_front", [61])
put("shirt_collar_band", [57, 58, 59, 60])
put("belt", [140, 141, 142, 144, 145, 146, 139, 143, 157, 159, 165, 166, 173, 174])
put("belt_loop", [137, 138, 175, 176])
put("buckle", [14, 15, 16, 17, 18, 88])
PC = {i: "stand_collar" for i in (9, 10, 11, 12)}
PC.update({i: "whitburn_ruffle_dropped" for i in range(0, 9)})
SKIRT = {"coat_shell", "coat_vent_underlap", "coat_lining", "front_edge_binding", "side_slit_binding", "hem_binding",
         "vent_binding"}

rig = bpy.data.objects["Armature"]
bones = {b.name for b in rig.data.bones}


def import_meshes(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(SRC / name / f"{name}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]
    keep = {}
    for o in new:
        if o.type == "MESH" and "LOD" not in o.name:
            mw = o.matrix_world.copy()
            o.parent = rig
            o.matrix_parent_inverse.identity()
            o.matrix_world = mw
            for m in list(o.modifiers):
                o.modifiers.remove(m)
            o.modifiers.new("Armature", "ARMATURE").object = rig
            keep[o.name] = o
    for o in new:
        if o.name not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    return keep


def islands(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    comp = {}
    n = 0
    for v in bm.verts:
        if v.index in comp:
            continue
        st = [v]
        comp[v.index] = n
        while st:
            a = st.pop()
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in comp:
                    comp[b.index] = n
                    st.append(b)
        n += 1
    bm.free()
    return np.array([comp[i] for i in range(len(me.vertices))]), n


def tag_parts(o, table):
    isl, n = islands(o.data)
    names = sorted(set(table.values()) | {"unassigned"})
    lab = [table.get(int(i), "unassigned") for i in isl]
    a = o.data.attributes.new("part", "INT", "POINT")
    a.data.foreach_set("value", [names.index(x) for x in lab])
    o["part_names"] = names
    info = {}
    for i in range(n):
        idx = np.flatnonzero(isl == i)
        co = np.array([tuple(o.matrix_world @ o.data.vertices[k].co) for k in idx])
        info[i] = dict(part=table.get(i, "unassigned"), verts=int(len(idx)),
                       bbox_min=[round(float(c), 3) for c in co.min(0)], bbox_max=[round(float(c), 3) for c in co.max(0)])
    return isl, info


wb = import_meshes("HUM_M_CLT_MiddleClass_Body_A_2")
coat = wb["HUM_M_CLT_MiddleClass_Body_A_2_Mesh"]
collar = wb["HUM_M_CLT_MiddleClass_Body_A_2_Collar_Mesh"]
dv = import_meshes("HUM_M_CLT_MiddleClass_Body_A_1")
davys = dv["HUM_M_CLT_MiddleClass_Body_A_1_Mesh"]
for o in dv.values():
    if o is not davys:
        bpy.data.objects.remove(o, do_unlink=True)
missing = sorted({g.name for o in (coat, collar, davys) for g in o.vertex_groups} - bones)
print("OUT groups without a bone in the workbench armature:", missing)

isl, info = tag_parts(coat, P)
cisl, cinfo = tag_parts(collar, PC)
# the jabot: Davys's 563-vertex island at the throat; delete the rest of his mesh
disl, dn = islands(davys.data)
sizes = np.bincount(disl)
jab = [i for i in range(dn) if sizes[i] == 563]
assert len(jab) == 1, jab
bm = bmesh.new()
bm.from_mesh(davys.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if disl[v.index] != jab[0]], context="VERTS")
bm.to_mesh(davys.data)
bm.free()
davys.name = "WB_Jabot"
davys.data.attributes.new("part", "INT", "POINT")
davys["part_names"] = ["jabot"]
# Whitburn's own ruffle goes (the jabot replaces it); its stand collar stays, under the jabot
bm = bmesh.new()
bm.from_mesh(collar.data)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if PC.get(int(cisl[v.index])) != "stand_collar"], context="VERTS")
bm.to_mesh(collar.data)
bm.free()
collar.name = "WB_StandCollar"
collar.data.attributes.new("part", "INT", "POINT")
collar["part_names"] = ["stand_collar"]
unassigned = [i for i, d in info.items() if d["part"] == "unassigned"]
print("OUT unassigned islands:", [(i, info[i]["verts"]) for i in unassigned])

# the skirt's flare, per 10-degree sector round the hips: dr/dz of the outer shell between the hem and the band top
names = coat["part_names"]
part = np.zeros(len(coat.data.vertices), int)
coat.data.attributes["part"].data.foreach_get("value", part)
CO = np.array([tuple(coat.matrix_world @ v.co) for v in coat.data.vertices])
AX = np.array([0.0, -0.01])                    # the hips' vertical axis (x, y) [mine, centre of the coat's hem box]
shell = (part == names.index("coat_shell")) & (CO[:, 2] < Z_TOP) & (CO[:, 2] > 0.70)
th = np.degrees(np.arctan2(CO[:, 0] - AX[0], CO[:, 1] - AX[1]))
rr = np.hypot(CO[:, 0] - AX[0], CO[:, 1] - AX[1])
slope = np.zeros(36)
for k in range(36):
    s = shell & (((th + 180) // 10).astype(int) % 36 == k)
    if s.sum() > 6:
        A = np.vstack([CO[s, 2], np.ones(s.sum())]).T
        b = np.linalg.lstsq(A, rr[s], rcond=None)[0][0]
        slope[k] = float(np.clip(-b, 0.0, 0.35))  # metres outward per metre down
slope = np.array([np.mean(slope[[(k - 1) % 36, k, (k + 1) % 36]]) for k in range(36)])
print("OUT flare dr/dz by sector (deg from front, +x):", {int(k * 10 - 180 + 5): round(s, 3) for k, s in enumerate(slope)})

results = {}
for key, target in LENGTHS.items():
    drop = HEM0 - target
    o = coat.copy()
    o.data = coat.data.copy()
    o.name = f"WB_Coat_{key}"
    bpy.context.scene.collection.objects.link(o)
    me = o.data
    pa = np.zeros(len(me.vertices), int)
    me.attributes["part"].data.foreach_get("value", pa)
    skirt_ids = {names.index(n) for n in SKIRT}
    bm = bmesh.new()
    bm.from_mesh(me)
    pl = bm.verts.layers.int.get("part")
    ol = bm.verts.layers.int.new("orig")
    for v in bm.verts:
        v[ol] = 1
    # new rows in the band, on the skirt islands only
    n_rows = max(0, math.ceil((Z_TOP - Z_LOW + drop) / ROW) - 1)
    geom_v = [v for v in bm.verts if v[pl] in skirt_ids]
    gv = set(geom_v)
    geom_e = [e for e in bm.edges if e.verts[0] in gv and e.verts[1] in gv]
    geom_f = [f for f in bm.faces if all(v in gv for v in f.verts)]
    for k in range(1, n_rows + 1):
        z = Z_LOW + (Z_TOP - Z_LOW) * k / (n_rows + 1)
        r = bmesh.ops.bisect_plane(bm, geom=geom_v + geom_e + geom_f, dist=1e-5,
                                   plane_co=(0, 0, z), plane_no=(0, 0, 1))
        # the cut's new vertices take the part of the original vertices they sit between
        todo = [v for v in bm.verts if not v[ol]]
        while todo:
            left = []
            for v in todo:
                nb = [e.other_vert(v) for e in v.link_edges if e.other_vert(v)[ol]]
                if nb:
                    v[pl] = nb[0][pl]
                    v[ol] = 1
                else:
                    left.append(v)
            assert len(left) < len(todo)
            todo = left
        geom_v = [v for v in bm.verts if v[pl] in skirt_ids]
        gv = set(geom_v)
        geom_e = [e for e in bm.edges if e.verts[0] in gv and e.verts[1] in gv]
        geom_f = [f for f in bm.faces if all(v in gv for v in f.verts)]
    lowest = 9.0
    for v in bm.verts:
        if v[pl] not in skirt_ids or v.co.z >= Z_TOP:
            continue
        w = min(1.0, (Z_TOP - v.co.z) / (Z_TOP - Z_LOW))
        d = drop * w
        t = math.degrees(math.atan2(v.co.x - AX[0], v.co.y - AX[1]))
        f = (t + 180) / 10 - 0.5                  # between sector centres, linearly: shell and lining move alike
        k0 = math.floor(f)
        sl = slope[k0 % 36] * (1 - (f - k0)) + slope[(k0 + 1) % 36] * (f - k0)
        dx, dy = v.co.x - AX[0], v.co.y - AX[1]
        r = math.hypot(dx, dy) or 1.0
        out = sl * d
        v.co.x += dx / r * out
        v.co.y += dy / r * out
        v.co.z -= d
        lowest = min(lowest, v.co.z)
    bm.verts.layers.int.remove(ol)
    bm.to_mesh(me)
    bm.free()
    if me.has_custom_normals:                  # the imported normals no longer fit the moved and cut skirt
        bpy.context.view_layer.objects.active = o
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.shade_smooth()
    sk = me.attributes.new("skirt", "INT", "POINT")
    pa = np.zeros(len(me.vertices), int)
    me.attributes["part"].data.foreach_get("value", pa)
    sk.data.foreach_set("value", [1 if p in skirt_ids else 0 for p in pa])
    # vertices that took weights from the bisect have them; check none lost all weights
    unweighted = sum(1 for v in me.vertices if not v.groups)
    results[key] = dict(target_hem_m=target, reached_hem_m=round(lowest, 4), drop_m=round(drop, 3), rows_added=n_rows,
                        verts=len(me.vertices), tris=sum(len(p.vertices) - 2 for p in me.polygons),
                        unweighted_verts=unweighted)
    print("OUT", key, results[key])
bpy.data.objects.remove(coat, do_unlink=True)

# the diamond parameterisation (UV "dia", metres): torso and skirts round the hips' axis; lapels and collar flat from
# the front; shoulder flaps and back yoke along the upper arm / across the back; sleeves and cuffs round the arm's axis
b = rig.data.bones
def arm(side):
    s, e, w = (rig.matrix_world @ b[n + "_" + side].head_local for n in ("Shoulder", "Elbow", "Wrist"))
    return s, e, w
def dia_uv(o):
    me = o.data
    pn = o["part_names"]
    pa = np.zeros(len(me.vertices), int)
    if "part" in me.attributes:
        me.attributes["part"].data.foreach_get("value", pa)
    uv = me.uv_layers.new(name="dia")
    for poly in me.polygons:
        u0 = None
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            p = o.matrix_world @ me.vertices[vi].co
            name = pn[pa[vi]]
            side = "L" if p.x > 0 else "R"
            if name in ("lapel", "collar", "lapel_binding"):
                u, v = p.x, p.z
            elif name in ("shoulder_flap", "shoulder_flap_trim", "sleeve", "cuff", "cuff_binding"):
                s, e, w = arm(side)
                a, c = ((e - s).normalized(), s) if name.startswith("shoulder") else ((w - s).normalized(), s)
                along = (p - c).dot(a)
                radial = (p - c) - a * along
                ref = Vector((0, 0, 1)) - a * a.z                  # the angle wraps under the arm
                ref.normalize()
                ang = math.atan2(ref.cross(radial).dot(a), ref.dot(radial))
                u, v = ang * 0.055, along           # radius of the arm about 5.5 cm [mine]
            else:
                # round the torso, 0 at the back, wrapping at the front opening; radius about 17 cm [mine]
                u = math.atan2(p.x - AX[0], -(p.y - AX[1])) * 0.17
                v = p.z
            if u0 is not None and name in ("shoulder_flap", "shoulder_flap_trim", "sleeve", "cuff", "cuff_binding"):
                period = 2 * math.pi * 0.055
                u += period * round((u0 - u) / period)       # no wrap of the angle inside one face
            u0 = u if u0 is None else u0
            uv.data[li].uv = (u, v)
for o in [bpy.data.objects[f"WB_Coat_{k}"] for k in LENGTHS] + [collar, davys]:
    dia_uv(o)

coll = bpy.data.collections.new("WB_Whitburn")
bpy.context.scene.collection.children.link(coll)
for o in [bpy.data.objects[f"WB_Coat_{k}"] for k in LENGTHS] + [collar, davys]:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
bpy.data.objects["WB_Coat_calf"].hide_render = True
bpy.data.objects["WB_Coat_orig"].hide_render = True

PARTS_JSON.parent.mkdir(parents=True, exist_ok=True)
summary = {}
for i, d in info.items():
    summary.setdefault(d["part"], []).append(i)
PARTS_JSON.write_text(json.dumps({
    "source": "HUM_M_CLT_MiddleClass_Body_A_2 (Lady Whitburn), main mesh 6252 v / 8451 tris; islands numbered by lowest "
              "vertex index (bmesh walk in vertex order); parts identified by eye on solo renders of each island",
    "jabot": "HUM_M_CLT_MiddleClass_Body_A_1 (Magpie Davys) main mesh, the 563-vertex island (y 1.40-1.63)",
    "parts": {k: sorted(v) for k, v in sorted(summary.items())},
    "islands": {str(i): d for i, d in info.items()},
    "collar_mesh": {str(i): d for i, d in cinfo.items()},
    "skirt_parts_lengthened": sorted(SKIRT),
    "lengthening": dict(band=[Z_LOW, Z_TOP], row_m=ROW, axis_xy=list(AX), flare_slope_by_sector=[round(s, 3) for s in slope],
                        results=results, note="hem heights 0.50 (knee) and 0.33 (mid-calf) are the agent's proposal"),
}, indent=1), encoding="utf-8")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT_BLEND), copy=True)
print("OUT saved", OUT_BLEND, "parts", PARTS_JSON)
