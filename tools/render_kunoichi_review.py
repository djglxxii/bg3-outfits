"""The Kunoichi garment review's renders (docs/garment-review.md §4): for one item, clay views on the body (front, back,
both sides, three-quarter), one view with a colour per piece, close-ups of every overlap, closure and cord end, and the
garment alone off the body; each picture labelled with the build. Never saves the workbench.

  tools\\bin\\blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/render_kunoichi_review.py -- item=clothes|footwear|accessories build=1.0.0.14 out=<folder> [res=900]

Then the labels and a contact sheet (the system Python, with PIL):  python tools/render_kunoichi_review.py label <folder> <build>

Renders are flipped to the game's handedness, as the other review renders: her left is on the picture's right in a
front view. Blender axes: +x her left, +y front, z up, metres.
"""
import sys
from pathlib import Path

ITEMS = {
    "clothes": ["KN_Top", "KN_TopBands", "KN_TopBow", "KN_TopCords", "KN_Brief", "KN_Skirt", "KN_Sash", "KN_Fan", "KN_FanCord"],
    "footwear": ["KN_Legging", "KN_LegPiping", "KN_Sandals", "KN_FootSkin"],
    "accessories": ["KN_Headband", "KN_HeadbandTails"],
}
# the fan and its hip cord moved from the accessories to the clothes on 2026-12-06 (the Top, Skirt and Fan)
# what is worn with the item in its views, so it is seen where it sits (drawn plain grey)
WITH = {"clothes": ["KN_Legging", "KN_LegPiping", "KN_Sandals", "KN_FootSkin"],
        "footwear": ["KN_Brief"],
        "accessories": ["KN_Top", "KN_TopBands", "KN_TopBow", "KN_TopCords", "KN_Brief", "KN_Skirt", "KN_Sash"]}
PALETTE = [(.85, .25, .2), (.2, .55, .9), (.95, .75, .15), (.3, .75, .35), (.65, .35, .85), (.95, .5, .75),
           (.15, .8, .8), (.6, .45, .25), (.9, .9, .9), (.4, .4, .95)]


def label(folder, build):
    from PIL import Image, ImageDraw
    folder = Path(folder)
    shots = sorted(p for p in folder.glob("*.png") if not p.name.startswith("sheet"))
    for p in shots:
        im = Image.open(p).convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 28), fill=(0, 0, 0))
        d.text((8, 8), f"Kunoichi {build} - {p.stem}", fill=(255, 255, 255))
        im.save(p)
    print("labelled", len(shots))


def render(opts):
    import bmesh  # noqa: F401
    import bpy
    import numpy as np
    from mathutils import Vector

    item, out = opts["item"], Path(opts["out"])
    if not out.is_absolute():                                    # Blender's own working folder is not the repo
        out = Path(__file__).resolve().parents[1] / out
    out.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    pieces = [bpy.data.objects[n] for n in ITEMS[item] if n in bpy.data.objects]
    worn = [bpy.data.objects[n] for n in WITH[item] if n in bpy.data.objects]

    def mat(name, rgb):
        m = bpy.data.materials.new(name)
        m.diffuse_color = (*rgb, 1)
        return m
    CLAY, SKIN, GREY = mat("RV_Clay", (.82, .80, .76)), mat("RV_Skin", (.72, .58, .50)), mat("RV_Grey", (.45, .45, .47))
    COLS = [mat(f"RV_C{i}", c) for i, c in enumerate(PALETTE)]
    keep = {o.name: [m for m in o.data.materials] for o in pieces + worn + [body]}

    def paint(o, mats, per_face=None):
        o.data.materials.clear()
        for m in mats:
            o.data.materials.append(m)
        idx = per_face if per_face is not None else [0] * len(o.data.polygons)
        o.data.polygons.foreach_set("material_index", idx)
        o.data.update()

    def clay():
        for o in pieces:
            paint(o, [CLAY])
        for o in worn:
            paint(o, [GREY])
        paint(body, [SKIN])

    def by_piece():
        k = 0
        for o in pieces:
            att = None
            for a in ("KN_Piece", "KN_Region"):
                if a in o.data.attributes and o.data.attributes[a].domain == "FACE":
                    att = a
                    break
            if att:                       # pieces sewn into one mesh: a colour per pattern piece
                v = np.zeros(len(o.data.polygons), np.int32)
                o.data.attributes[att].data.foreach_get("value", v)
                if att == "KN_Piece" and "KN_Region" in o.data.attributes:
                    r = np.zeros(len(o.data.polygons), np.int32)
                    o.data.attributes["KN_Region"].data.foreach_get("value", r)
                    v = v * 10 + r
                u = sorted(set(v.tolist()))
                paint(o, [COLS[(k + i) % len(COLS)] for i in range(len(u))], [u.index(x) for x in v])
                k += len(u)
            else:
                paint(o, [COLS[k % len(COLS)]])
                k += 1
        for o in worn:
            paint(o, [GREY])
        paint(body, [SKIN])

    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = False
    res = int(opts.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("RV_Cam", bpy.data.cameras.new("RV_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    def P(o):
        return np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
    allp = np.vstack([P(o) for o in pieces])
    lo, hi = allp.min(0), allp.max(0)
    centre = (lo + hi) / 2
    span = float(max(hi[2] - lo[2], hi[0] - lo[0]) * 1.15 + .05)

    def shoot(name, target, d, scale, shown):
        for o in scene.objects:
            o.hide_render = o not in shown and o is not cam
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = scale
        cam.data.clip_start, cam.data.clip_end = .1, 10
        cam.scale = (-1, 1, 1)                                   # the game's handedness
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    if any(o.name == "KN_Legging" for o in list(pieces) + list(worn)):      # the game masks feet, shins and knees under the
        import bmesh                                                          # footwear: so do the renders (never saved)
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".claude/skills/bg3-outfit-blender/scripts"))
        import meshlib as ml_
        code = ml_.body_region_codes(body, 150)
        hid = {i for i, c in enumerate(code) if any(abs(c - h) <= 2.5 for h in (150, 36, 15))}
        bm = bmesh.new()
        bm.from_mesh(body.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in hid for v in f.verts)], context="FACES")
        bm.to_mesh(body.data)
        bm.free()
    on = set(pieces) | set(worn) | {body}
    clay()
    for name, d in (("clay-front", (0, 1, .05)), ("clay-back", (0, -1, .08)), ("clay-her-left", (1, .05, .05)),
                    ("clay-her-right", (-1, .05, .05)), ("clay-three-quarter", (.7, 1, .25))):
        shoot(f"{name}", centre, d, span, on)
    for name, d in (("alone-front", (0, 1, .05)), ("alone-back", (0, -1, .08)), ("alone-her-left", (1, .05, .05))):
        shoot(name, centre, d, span, set(pieces))
    if item == "clothes":                  # what the skirt hides: the brief, with the body and nothing else
        brief = [ob_ for ob_ in pieces if ob_.name == "KN_Brief"]
        bc = tuple(P(brief[0]).mean(0))
        for name, d in (("brief-front", (0, 1, .05)), ("brief-back", (0, -1, .05)), ("brief-her-left", (1, 0, .05))):
            shoot(name, bc, d, .40, set(brief) | {body})
    by_piece()
    shoot("pieces-front", centre, (.35, 1, .1), span, on)
    shoot("pieces-back", centre, (-.35, -1, .1), span, on)

    # close-ups: every overlap, closure and cord end
    def mean(o, cond):
        q = P(o)
        q = q[cond(q)]
        return tuple(q.mean(0)) if len(q) else None
    ob = bpy.data.objects
    close = []
    if item == "clothes":
        bow = mean(ob["KN_Sash"], lambda q: (q[:, 0] > .1) & (q[:, 1] > .03) & (q[:, 2] > 1.0))
        close += [("sash-bow-her-left-hip", bow, (1, 1.2, .2), .22),
                  ("sash-tails-her-left", (bow[0], bow[1], bow[2] - .08), (1, .6, 0), .30),
                  ("open-hip-her-right", (-.17, .01, 1.06), (-1, .35, .1), .26),
                  ("open-hip-her-left", (.17, .01, 1.06), (1, -.1, .1), .26),
                  ("back-channel-centre", (0, -.09, 1.09), (0, -1, .25), .24),
                  ("back-channel-from-above", (0, -.08, 1.08), (0, -1, 1.1), .30),
                  ("front-channel-and-panel", (0, .1, 1.05), (0, 1, .15), .26),
                  ("front-panel-hem", (0, .1, .80), (.3, 1, -.1), .26),
                  ("half-skirt-end-her-left", (.17, -.03, .92), (1, -.3, 0), .30),
                  ("half-skirt-end-her-right", (-.17, -.03, .92), (-1, -.3, 0), .30),
                  ("half-skirt-hem-back", (0, -.12, .80), (0, -1, -.15), .32),
                  ("back-channel-end-her-left", (.15, -.01, 1.08), (1, -.6, .15), .18),
                  ("back-channel-end-her-right", (-.15, -.01, 1.08), (-1, -.6, .15), .18),
                  ("half-skirt-hem-level-back", (0, -.10, .85), (0, -1, 0), .50)]
        lace = lambda s: mean(ob["KN_TopCords"], lambda q: (s * q[:, 0] > .09) & (q[:, 1] > 0))   # noqa: E731
        topz = P(ob["KN_Top"])[:, 2].max()
        close += [("top-side-lacing-her-left", lace(1), (1, .3, .05), .22),
                  ("top-side-lacing-her-right", lace(-1), (-1, .3, .05), .22),
                  ("top-back-ties", mean(ob["KN_TopCords"], lambda q: q[:, 1] < -.04), (0, -1, .1), .26),
                  ("top-nape-closure", (0, -.04, topz - .03), (0, -1, .3), .16),
                  ("top-front-lap", (0, .12, 1.30), (0, 1, .05), .30),
                  ("brief-hip-cord-her-right", (-.15, .05, 1.08), (-1, .5, .1), .20)]
        fan = mean(ob["KN_Fan"], lambda q: q[:, 2] > 0)
        close += [("fan-in-hip-cord-back", fan, (0, -1, .1), .30), ("fan-side", fan, (1, -.2, .05), .30),
                  ("fan-top-at-cord", (fan[0], fan[1], fan[2] + .06), (.5, -1, .4), .14),
                  ("hip-cord-front", (0, .08, 1.10), (0, 1, .1), .30), ("hip-cord-her-left", (.17, 0, 1.10), (1, 0, .1), .26),
                  ("hip-cord-over-brief-cord-her-right", (-.15, -.007, 1.10), (-1, .2, .3), .08)]
        # the opened fan (2026-12-06): the rivet and the stick tails at the pivot, the pleated leaf's top edge; the hip
        # cord's knot and its two tails, her back left beside the fan
        piv = mean(ob["KN_Fan"], lambda q: q[:, 2] < q[:, 2].min() + .01)
        close += [("fan-pivot-rivet", piv, (.3, -1, .1), .06), ("fan-pivot-from-her-right", piv, (-1, -.3, .1), .06),
                  ("fan-leaf-top", (fan[0], fan[1], P(ob["KN_Fan"])[:, 2].max() - .02), (.2, -1, .6), .12),
                  ("hip-cord-knot", (.07, -.12, 1.10), (.35, -1, .05), .10),
                  ("hip-cord-knot-side", (.07, -.12, 1.10), (1, -.3, .05), .10)]
    elif item == "footwear":
        for s, side in ((1, "her-left"), (-1, "her-right")):
            close += [(f"sandal-top-{side}", (s * .09, .05, .04), (s * .3, 1, .9), .20),
                      (f"sandal-outside-{side}", (s * .1, 0, .05), (s, 0, .1), .24),
                      (f"sandal-heel-{side}", (s * .09, -.05, .06), (s * .2, -1, .2), .20),
                      (f"legging-top-{side}", (s * .09, 0, .78), (s * .7, 1, .1), .22),
                      (f"legging-top-inner-thigh-{side}", (s * .06, .01, .76), (-s * .6, .8, .1), .14),
                      (f"ankle-buckle-{side}", (s * .13, -.049, .133), (s, .25, .15), .06),
                      (f"heel-strap-keeper-{side}", (s * .094, -.10, .128), (s * .4, -1, .3), .06),
                      (f"thong-into-sole-outside-{side}", (s * .15, .01, .02), (s, .3, .3), .07),
                      (f"thong-into-sole-inside-{side}", (s * .06, .06, .025), (-s, .4, .3), .07),
                      (f"toe-post-{side}", (s * .09, .116, .04), (s * .2, 1, .6), .05)]
            bare = on - {ob["KN_Sandals"]}                         # the legging's edges and stirrup with the sandal hidden
            close += [(f"no-sandal-heel-opening-{side}", (s * .09, -.06, .07), (s * .3, -1, .2), .16, bare),
                      (f"no-sandal-toe-edge-{side}", (s * .1, .09, .035), (s * .2, 1, .7), .14, bare),
                      (f"no-sandal-stirrup-under-arch-{side}", (s * .09, 0, .02), (s * .3, .2, -1), .28, bare - {body})]
    else:
        hz = P(ob["KN_Headband"])[:, 2].mean()
        close += [("headband-back-knot", (0, -.08, hz), (0, -1, .1), .22), ("headband-front", (0, .08, hz), (0, 1, .05), .24),
                  ("headband-tails", (0, -.1, hz - .12), (.5, -1, 0), .36)]
    clay()
    for name, t, d, s, *shown in close:
        if t is not None:
            shoot(f"close-{name}", t, d, s, shown[0] if shown else on)
    for o in pieces + worn + [body]:
        paint(o, keep[o.name])
    print("OUT rendered", out, flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "label":
        label(sys.argv[2], sys.argv[3])
    else:
        render(dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:] if "=" in a))
