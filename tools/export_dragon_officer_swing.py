"""Dragon Officer Outfit: the vial swing test (2026-12-02). Two test tunics whose vials the game's cloth simulation moves.

The user wants the vials to "freely move with gravity and motion if possible". At rest they hang 2-18 mm outside the
body's cloth colliders, so the game's cloth can carry them there (docs/developer-handbook.md, 2026-12-02). A flask is
rigid and cloth is not, so the vials are not simulated as drawn: a hidden proxy moves them
(docs/windows-workflow.md, "Cloth settings and proxies"; the skill's references/cloth.md §5).

Each test tunic is the tunic's own pieces in four meshes:
- Body: every piece but the vials, as tools/export_dragon_officer.py joins them;
- Skin: the thigh skin piece;
- Vials: both vials, flagged Cloth; red 0 on each jump ring (it stays on the ring), 1 on the links and the flask;
- Vials_Proxy: for each vial a strip two particles wide and four rows long down the chain's line: at the jump ring
  (red 0: pinned to the skin), half way down the chain, at the cap's top and at the tip (red 1). One long span covers
  the whole flask, so the flask can only move as that span does: it cannot bend [reasoning; not seen in game].
The two differ only in art/cloth.json: A is loose (AnimDriveSpringForce 5), B is firm (40) [mine: Robe_D has 50, the
close Mulhorandi skirt 25]. An item with a cloth mesh gets no distance versions (the builder refuses them).

Both GLBs hold the tunic's edited Larian mesh and are not in Git (.gitignore).

  blender.cmd --background reference/game/workbench/dragon-officer.blend --python-exit-code 1
      --python tools/export_dragon_officer_swing.py
"""
import json
import shutil
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import exportlib as xl  # noqa: E402

BODY = ["DO_Dress", "DO_Belt", "DO_Buckle", "DO_HipStrap", "DO_Rings", "DO_RingKeepers", "DO_Studs", "DO_Pauldrons"]
VIALS = ["DO_VialL", "DO_VialR"]
HALF = 0.006                                   # m: the strip's half width [mine]
SETS = {"dragon-officer-swing-a": {"AnimDriveSpringForce": 5, "Damping": [0.02, 0.02, 0.02]},
        "dragon-officer-swing-b": {"AnimDriveSpringForce": 40, "Damping": [0.05, 0.05, 0.05]}}
MODULE = "DragonOfficerSwingA"                 # the first project's; the second GLB's names are rewritten below


def out(*a):
    print("OUT", *a, flush=True)


def islands(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    seen, comps = set(), []
    for v in bm.verts:
        if v.index in seen:
            continue
        stack, comp = [v], []
        seen.add(v.index)
        while stack:
            a = stack.pop()
            comp.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen:
                    seen.add(b.index)
                    stack.append(b)
        comps.append(comp)
    bm.free()
    return comps


def paint(obj, red):
    me = obj.data
    corner = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", corner)
    cols = np.zeros((len(me.loops), 4), np.float32)
    cols[:, 0], cols[:, 3] = np.asarray(red, np.float32)[corner], 1.0
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", cols.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = me.color_attributes.find(ca.name)


main = bpy.context.window.scene
rig = bpy.data.objects["Armature"]
mat = bpy.data.materials.get("DO_Export") or bpy.data.materials.new("DO_Export")
named = lambda s: f"HUM_F_ARM_{MODULE}_{s}"    # noqa: E731
body = xl.build(named("Body"), BODY, mat, rig)
skin = xl.build(named("Skin"), ["DO_Thigh_Skin"], mat, rig, True)

# ---- the vials: paint, and each one's line for the proxy
copies, strips = [], []
for name in VIALS:
    c = xl.prepare(name, mat)
    me = c.data
    V = [c.matrix_world @ v.co for v in me.vertices]
    isl = islands(me)
    jump = max(isl, key=lambda comp: max(V[i].z for i in comp))
    flask = max(isl, key=len)
    cj = sum((V[i] for i in jump), Vector()) / len(jump)
    tip = max((V[i] for i in flask), key=lambda p: (p - cj).length)
    D = (tip - cj).normalized()
    d_cap = min((V[i] - cj).dot(D) for i in flask)
    d_tip = (tip - cj).dot(D)
    free = np.ones(len(V), np.float32)
    free[jump] = 0.0
    at = me.attributes.new("DO_Free", "FLOAT", "POINT")
    at.data.foreach_set("value", free)
    w = {c.vertex_groups[g.group].name: g.weight for g in me.vertices[0].groups if g.weight > 0}
    strips.append((cj, D, [0.0, d_cap / 2, d_cap, d_tip], w))
    copies.append(c)
    out(f"{name}: {len(isl)} parts; jump ring {len(jump)} vertices pinned; the chain's line {1000 * d_tip:.0f} mm, the cap's top at {1000 * d_cap:.0f}; weights {w}")
vials = xl.join(copies, named("Vials"), rig)
free = np.empty(len(vials.data.vertices), np.float32)
vials.data.attributes["DO_Free"].data.foreach_get("value", free)
paint(vials, free)
out(f"Vials: {int(free.sum())} free, {int((free == 0).sum())} pinned vertices")

# ---- the proxy
PV, PF, PR, PW = [], [], [], []
for cj, D, rows, w in strips:
    S = D.cross(Vector((0, 1, 0))).normalized()
    base = len(PV)
    for k, d in enumerate(rows):
        for sgn in (-1, 1):
            PV.append(tuple(cj + D * d + S * (sgn * HALF)))
            PR.append(0.0 if k == 0 else 1.0)
            PW.append(w)
    for k in range(len(rows) - 1):
        a = base + 2 * k
        PF += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
pm = bpy.data.meshes.new(named("Vials_Proxy"))
pm.from_pydata(PV, [], PF)
pm.update()
uv = pm.uv_layers.new(name="UVMap")
for li, loop in enumerate(pm.loops):
    v = loop.vertex_index
    uv.data[li].uv = (0.05 + 0.02 * (v % 2) + 0.05 * (v // 8), 0.05 + 0.02 * ((v % 8) // 2))
pm.materials.append(mat)
proxy = bpy.data.objects.new(named("Vials_Proxy"), pm)
main.collection.objects.link(proxy)
proxy.parent = rig
mod = proxy.modifiers.new("Armature", "ARMATURE")
mod.object = rig
for i, w in enumerate(PW):
    for g, x in w.items():
        (proxy.vertex_groups.get(g) or proxy.vertex_groups.new(name=g)).add([i], x, "REPLACE")
paint(proxy, PR)
out(f"Vials_Proxy: {len(PV)} particles, {len(PF)} triangles; spans (mm) {[round(1000 * (b - a)) for a, b in zip(strips[0][2], strips[0][2][1:])]}, {2000 * HALF:.0f} wide")

built = [(body, False, False), (skin, False, False), (vials, True, False), (proxy, True, True)]
for order, (o, cloth, physics) in enumerate(built, 1):
    lp = o.data.ls_properties
    lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False, 0, 0.0, order
    lp.cloth, lp.cloth_physics = cloth, physics
ex = bpy.data.scenes.new("Export_" + MODULE)
for o, _, _ in built:
    main.collection.objects.unlink(o)
    ex.collection.objects.link(o)
ex.collection.objects.link(rig)
bpy.context.window.scene = ex
for o in ex.objects:
    o.hide_set(False)
    o.select_set(True)
bpy.context.view_layer.objects.active = body
lp = ex.ls_properties
lp.game, lp.root_model_name, lp.xflip_on_export, lp.metadata_version = "bg3", f"HUM_F_{MODULE}_Rig", False, 3
slugs = list(SETS)
first = ROOT / "projects" / slugs[0] / "art/mesh/HUM_F.glb"
assert bpy.ops.export_scene.gltf(filepath=str(first), export_format="GLB", export_materials="NONE", use_selection=True,
                                 use_active_scene=True, export_tangents=True, export_animations=False,
                                 export_vertex_color="ACTIVE") == {"FINISHED"}
blob = first.read_bytes()
size = int.from_bytes(blob[12:16], "little")
g = json.loads(blob[20:20 + size])
for m in g["meshes"]:
    p = m["primitives"][0]
    out(m["name"], g["accessors"][p["attributes"]["POSITION"]]["count"], "vertices,", g["accessors"][p["indices"]]["count"] // 3, "triangles, COLOR_0", "COLOR_0" in p["attributes"])

# the second project: the same GLB under its own module's names (the JSON chunk rewritten, padded to four bytes)
for slug in slugs:
    project = ROOT / "projects" / slug
    module = json.loads((project / "outfit.json").read_text(encoding="utf-8"))["module"]
    if slug != slugs[0]:
        text = json.dumps(g, separators=(",", ":")).replace(MODULE, module).encode("utf-8")
        text += b" " * (-len(text) % 4)
        rest = blob[20 + size:]
        total = 12 + 8 + len(text) + len(rest)
        (project / "art/mesh/HUM_F.glb").write_bytes(blob[:8] + total.to_bytes(4, "little") + len(text).to_bytes(4, "little") + blob[16:20] + text + rest)
    (project / "art/cloth.json").write_text(json.dumps({"comment": "The vial swing test: a loose and a firm chain", "meshes": {"Vials": SETS[slug]}}, indent=2) + "\n", encoding="utf-8")
    for f in ("BM.png", "NM.png", "PM.png", "MSK.png"):
        shutil.copy(ROOT / "projects/dragon-officer-tunic/art/textures" / f, project / "art/textures" / f)
    shutil.copy(ROOT / "projects/dragon-officer-tunic/art/material.json", project / "art/material.json")
    out("exported", project / "art/mesh/HUM_F.glb", SETS[slug])
