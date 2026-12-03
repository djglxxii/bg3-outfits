r"""Pop Princess shoes item (Mary Janes, 2026-12-03), stage 5: give the refit leg warmer back its approved UVs.

tools/create_pop_princess_warmers.py (--shoe=maryjane) rebuilds PP_Warmer on the same grid as the high-tops' warmer,
only pushed out over the Mary Janes, so its vertices, faces and loops keep their order. This copies, by index, the UV
layers (UVMap, uv_seam) and the face/loop attributes the UV and texture stages wrote (PP_UVGroup) from PP_Warmer in the
backup taken before the swap (reference/game/workbench/pop-princess-pre-maryjanes.blend), so the warmer keeps the stage 5
layout and the white rib-knit maps (Warmer_*.png) fit it unchanged. It checks the topology first and copies nothing if
the face lists differ. Area change, measured 2026-12-03: p5-p95 about 0.90-1.21 in the bottom band over the shoe,
unchanged above.

  toolsinlender.cmd --background reference\game\workbench\pop-princess.blend --python-exit-code 1       --python tools\pop_princess_warmer_uv_copy.py -- [--save]
"""
import bpy, sys
import numpy as np
SAVE = "--save" in sys.argv
src_path = str(__import__("pathlib").Path(__file__).resolve().parents[1] / "reference/game/workbench/pop-princess-pre-maryjanes.blend")
with bpy.data.libraries.load(src_path, link=False) as (fr, to):
    to.objects = ["PP_Warmer"]
old = to.objects[0]; old.name = "OLD_Warmer"
new = bpy.data.objects["PP_Warmer"]
mo, mn = old.data, new.data
print("UV verts", len(mo.vertices), len(mn.vertices), "faces", len(mo.polygons), len(mn.polygons), "loops", len(mo.loops), len(mn.loops))
same = all(a.vertices[:] == b.vertices[:] for a, b in zip(mo.polygons, mn.polygons))
print("UV same topology", same, "uv layers old", [u.name for u in mo.uv_layers], "new", [u.name for u in mn.uv_layers])
attrs_old = {a.name for a in mo.attributes}
print("UV old attrs", sorted(attrs_old))
if same:
    for u in mo.uv_layers:
        dst = mn.uv_layers.get(u.name) or mn.uv_layers.new(name=u.name)
        buf = np.zeros(len(mo.loops) * 2, np.float32); u.data.foreach_get("uv", buf); dst.data.foreach_set("uv", buf)
    # copy any face/loop attributes the UV/texture stages wrote (groups), if missing
    for a in mo.attributes:
        if a.name.startswith(".") or a.name in ("position",) or a.name in {x.name for x in mn.attributes}:
            continue
        b = mn.attributes.new(a.name, a.data_type, a.domain)
        key = "value" if hasattr(a.data[0], "value") else "vector"
        vals = [getattr(d, key) for d in a.data]
        for d, v in zip(b.data, vals):
            setattr(d, key, v)
        print("UV copied attribute", a.name, a.domain)
    # stretch: per face 3D area / UV area, new vs old
    def ratio(me, uvl):
        r = []
        for p in me.polygons:
            vs = [me.vertices[i].co for i in p.vertices]
            a3 = p.area
            uvs = [uvl.data[li].uv for li in p.loop_indices]
            a2 = 0.5 * abs(sum(uvs[i].x * uvs[(i + 1) % len(uvs)].y - uvs[(i + 1) % len(uvs)].x * uvs[i].y for i in range(len(uvs))))
            r.append(a3 / max(a2, 1e-12))
        return np.array(r)
    ro = ratio(mo, mo.uv_layers[0]); rn = ratio(mn, mn.uv_layers[0])
    q = rn / ro
    print("UV area change new/old: p1 %.3f p50 %.3f p99 %.3f max %.3f" % tuple(np.percentile(q, [1, 50, 99, 100])))
    zs = np.array([(new.matrix_world @ p.center).z for p in mn.polygons])
    for lo, hi in ((0.0, 0.15), (0.15, 0.25), (0.25, 0.4), (0.4, 0.6)):
        s = (zs >= lo) & (zs < hi)
        print(f"UV z {lo}-{hi}: area change p5 {np.percentile(q[s],5):.3f} p50 {np.percentile(q[s],50):.3f} p95 {np.percentile(q[s],95):.3f}")
bpy.data.objects.remove(old)
if SAVE and same:
    bpy.ops.wm.save_mainfile(); print("UV saved")
