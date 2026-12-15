"""Santa's Enchantress Outfit, stage 7: export each item as one skinned GLB (HUM_F). A fork of tools/export_harlequin.py.

The steps are exportlib's (.claude/skills/bg3-outfit-blender/scripts/exportlib.py, which says what the export refuses).
Each item is one mesh on one material: its pieces are copied, joined and exported from a scene holding only that mesh
and the Armature. The workbench is never saved. Then tools/make_lods.py gives each item its distance versions.

Three texture sets (tools/uv_santa_enchantress.py), each shared by the items cut from it:
- the clothes' (SE_ClothesItem): the Clothes, the Bustier (its pieces only) and the Skirt (the skirt, belt and briefs);
- the boots' (SE_BootsItem); its Skin mesh SE_Leg_Skin (tools/skin_santa_enchantress_boots.py), the reshaped
  knee above the shaft, drawn on her own skin (material.json skin_suffix) since 1.0.0.2;
- the gloves' (SE_GlovesItem, SE_ChokerItem): the Gloves, the Choker, and the Gloves and Choker together.
A variant's pieces go into a collection made for this session only (never saved), as export_item exports whole
collections. Every piece is laid out whole and unflipped (nothing mirrored). No skin piece: the GLB holds no Larian
geometry apart from the briefs' shape (Larian-derived, private repo).

Crossings at rest by design: each bell's top loop is sunk 0.5 mm into its tip, cast as one (garment review, choker
pass 3, 2026-12-15): 44 triangle pairs on the skirt's bell, 88 on the two stocking bells, 42 on the choker's.

  blender.cmd --background reference/game/workbench/santa-enchantress.blend --python-exit-code 1
      --python tools/export_santa_enchantress.py -- [--item clothes|bustier|skirt|boots|gloves|choker|gloves-choker]
  blender.cmd --background --python-exit-code 1 --python tools/make_lods.py -- project=santa-enchantress-<item> write=1
"""
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ONLY = ARGS[ARGS.index("--item") + 1] if "--item" in ARGS else None
BODY = "HUM_F"
BUSTIER = ["SE_Bustier", "SE_Frogs", "SE_BustierBows", "SE_BustierFur", "SE_BustierFurCards"]
SKIRT = ["SE_Skirt", "SE_SkirtFur", "SE_SkirtFurCards", "SE_SkirtPom", "SE_SkirtBow", "SE_SkirtBell", "SE_BeltLoops",
         "SE_Belt", "SE_Buckle", "SE_Briefs"]
BOOTS = ["SE_BootUpper", "SE_BootSole", "SE_BootStrap", "SE_BootBuckle", "SE_BootZip"]
# the cuffs and the hose their own mesh: all in one held 78,178 GLB vertices (with the fur still 65,750), over 65,535
HOSE = ["SE_BootFur", "SE_BootFurCards", "SE_Stocking", "SE_StockingBows", "SE_StockingBells"]
GLOVES = ["SE_Gloves", "SE_GloveFur", "SE_GloveFurCards"]
CHOKER = ["SE_Choker"]
# item: (project slug, [(mesh suffix, its pieces in export order), ...], material, {suffix: crossings at rest by design})
ITEMS = {
    "clothes": ("santa-enchantress-clothes", [("Body", BUSTIER + SKIRT)], "SE_ClothesExport", {"Body": 44}),
    "bustier": ("santa-enchantress-bustier", [("Body", BUSTIER)], "SE_ClothesExport", {}),
    "skirt": ("santa-enchantress-skirt", [("Body", SKIRT)], "SE_ClothesExport", {"Body": 44}),
    "boots": ("santa-enchantress-boots", [("Body", BOOTS), ("Hose", HOSE), ("Skin", ["SE_Leg_Skin"])], "SE_BootsExport",
              {"Hose": 88}),   # the leg form drawn as her own skin since 1.0.0.2 (the knee clipped through the shaft)
    "gloves": ("santa-enchantress-gloves", [("Body", GLOVES)], "SE_GlovesExport", {}),
    "choker": ("santa-enchantress-choker", [("Body", CHOKER)], "SE_GlovesExport", {"Body": 42}),
    "gloves-choker": ("santa-enchantress-gloves-choker", [("Body", GLOVES + CHOKER)], "SE_GlovesExport", {"Body": 42}),
}
if ONLY not in (None, *ITEMS):
    raise SystemExit(f"--item {ONLY}: items: {', '.join(ITEMS)}")


def weld_slivers(o, dist=0.00005):
    """A fur card's root sits on the band's rim in places with two corners 0.02 mm apart (SE_BootFurCards, 2026-12-15):
    the sliver's tangent is unstable and its neighbours' average cancels to nothing. Corners closer than `dist` are
    welded and the faces that collapse go. This session only (never saved)."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n0 = len(bm.faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    gone = n0 - len(bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return gone


def merge_twins(path, dot=0.9995):
    """GLB vertices at one place with one UV (at half precision), one set of bones and weights, and normals and tangents
    within `dot` of each other: LSLib packs them alike and merges them, and the GR2's index buffer then overruns
    ("Value[n] is out of bounds", the Clothes, 2026-12-15: the fur cards' corners, whose tangents MikkTSpace gives a hair
    apart). Each such set becomes its first vertex here, so LSLib finds nothing to merge. Returns {mesh: merged}."""
    import numpy as np
    import lodlib as ll
    gltf, binary = ll.read_glb(path)
    merged = {}
    for m in gltf["meshes"]:
        p = m["primitives"][0]
        A = {k: ll.accessor(gltf, binary, i) for k, i in p["attributes"].items()}
        T = ll.accessor(gltf, binary, p["indices"]).astype(np.int64)
        n = len(A["POSITION"])
        key = np.concatenate([A["POSITION"], A["TEXCOORD_0"].astype(np.float16).astype(np.float32),
                              A["JOINTS_0"].astype(np.float32), np.round(A["WEIGHTS_0"] * 255)], 1)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        rep = np.arange(n)
        order = np.argsort(inv, kind="stable")
        Nn, Tt = A["NORMAL"], A["TANGENT"]
        bounds = np.flatnonzero(np.diff(inv[order])) + 1
        for grp in np.split(order, bounds):
            if len(grp) < 2:
                continue
            for j, v in enumerate(grp[1:], 1):
                for u in grp[:j]:
                    if rep[u] == u and Nn[u] @ Nn[v] > dot and Tt[u, :3] @ Tt[v, :3] > dot and Tt[u, 3] == Tt[v, 3]:
                        rep[v] = u
                        break
        if (rep == np.arange(n)).all():
            continue
        keep = np.flatnonzero(rep == np.arange(n))
        new = np.full(n, -1)
        new[keep] = np.arange(len(keep))
        Tn = new[rep[T]]
        merged[m["name"]] = int(n - len(keep))
        for k, i in list(p["attributes"].items()):
            like = gltf["accessors"][i]
            data = A[k][keep]
            raw = np.ascontiguousarray(data).tobytes()
            gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(raw), "target": 34962})
            binary += raw + b"\0" * (-len(raw) % 4)
            a = {"bufferView": len(gltf["bufferViews"]) - 1, "componentType": like["componentType"], "count": len(data),
                 "type": like["type"]}
            if k == "POSITION":
                a.update(min=data.min(0).tolist(), max=data.max(0).tolist())
            if "normalized" in like:
                a["normalized"] = like["normalized"]
            gltf["accessors"].append(a)
            p["attributes"][k] = len(gltf["accessors"]) - 1
        like = gltf["accessors"][p["indices"]]
        raw = Tn.astype(ll.COMP[like["componentType"]]).tobytes()
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(raw), "target": 34963})
        binary += raw + b"\0" * (-len(raw) % 4)
        gltf["accessors"].append({"bufferView": len(gltf["bufferViews"]) - 1, "componentType": like["componentType"],
                                  "count": len(Tn), "type": "SCALAR"})
        p["indices"] = len(gltf["accessors"]) - 1
    if merged:
        gltf, binary = ll.drop_lods(gltf, binary)       # keeps every close-up mesh; compacts the data to what is used
        ll.write_glb(path, gltf, binary)
    return merged


def unify_normals(o, dot=0.9999):
    """A card's corners at one vertex whose custom normals differ by a hair (1e-4) are written as two GLB vertices
    that LSLib packs alike and merges, and its index buffer then overruns ("Value[n] is out of bounds", the Clothes,
    2026-12-15). Such corners take one normal, their mean. This session only (never saved)."""
    me = o.data
    nrm = [lp.normal.copy() for lp in me.loops]
    by_v = {}
    for lp in me.loops:
        by_v.setdefault(lp.vertex_index, []).append(lp.index)
    changed = 0
    for loops in by_v.values():
        groups = []
        for li in loops:
            for g in groups:
                if nrm[g[0]].dot(nrm[li]) > dot:
                    g.append(li)
                    break
            else:
                groups.append([li])
        for g in groups:
            if len(g) > 1 and any(nrm[k] != nrm[g[0]] for k in g):
                mean = sum((nrm[k] for k in g), nrm[g[0]] * 0).normalized()
                for k in g:
                    nrm[k] = mean
                changed += 1
    if changed:
        me.normals_split_custom_set(nrm)
    return changed


def untwist_tangents(o):
    """Loops MikkTSpace leaves without a tangent (Divine refuses the GLB: "Invalid TangentModel"). On the fur cards a
    corner's custom normal lies in its face's plane (it points along the pile, for the light) and the face's u
    direction runs along it, so nothing of the tangent is left. Those corners' normals lean 25% toward their face's own,
    which keeps the light along the pile. This session only (never saved)."""
    me = o.data
    if not me.uv_layers or any(p.loop_total > 4 for p in me.polygons):
        return 0
    total = 0
    for _ in range(6):                 # a leant normal can leave a neighbour without one: again until none
        me.calc_tangents()
        bad = {lp.index for lp in me.loops if lp.tangent.length < 1e-6}
        if not bad:
            break
        total += len(bad)
        face_n = {}
        for pl in me.polygons:
            for li in pl.loop_indices:
                face_n[li] = pl.normal.copy()
        nrm = [lp.normal.copy() for lp in me.loops]
        me.free_tangents()
        for li in bad:
            nrm[li] = (nrm[li] + 0.25 * face_n[li]).normalized()
        me.normals_split_custom_set(nrm)
    me.free_tangents()
    me.calc_tangents()
    left = sum(1 for lp in me.loops if lp.tangent.length < 1e-6)
    me.free_tangents()
    if left:
        raise RuntimeError(f"{o.name}: {left} loops still without a tangent")
    return total


for o in {bpy.data.objects[n] for _, (_, ms, _, _) in ITEMS.items() for _, ps in ms for n in ps}:
    if o.name.endswith(("FurCards", "SkirtFur")):     # the skirt fur rebuilt on drape v4 had 2 zero-area triangles
        g = weld_slivers(o)
        if g:
            print(f"OUT {o.name}: {g} sliver faces welded away")
    k = untwist_tangents(o)
    if o.name.endswith("FurCards"):
        u = unify_normals(o)
        if u:
            print(f"OUT {o.name}: {u} vertices' near-equal corner normals made one")
            untwist_tangents(o)
    import mdlib                        # corners one float step apart: LSLib merges them and its indices overrun
    mdlib.snap_uvs(o.data)              # (failure-modes.md; MD's skirt and the briefs, 2026-12-15)
    if k:
        print(f"OUT {o.name}: {k} loops without a tangent: their normals leant toward their faces'")
for key, (slug, meshes, material, joint) in ITEMS.items():
    if ONLY not in (None, key):
        continue
    coll = bpy.data.collections.new(f"SE_Export_{key}")          # this session's collection of the item's pieces
    bpy.context.scene.collection.children.link(coll)
    for _, pieces in meshes:
        for n in pieces:
            coll.objects.link(bpy.data.objects[n])
    xl.export_item(ROOT / "projects" / slug, (coll.name,), meshes, body=BODY, material=material, joints=(joint, {}))
    print("OUT", slug, "GLB twins merged", merge_twins(ROOT / "projects" / slug / "art/mesh/HUM_F.glb"))
