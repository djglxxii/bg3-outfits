"""Kunoichi top, made to measure (fourth start, 2026-12-04): the Marvelous Designer drape of the drafted pattern
(tools/kunoichi_md_pattern.py, kunoichi_md_made.py place) brought into the workbench with real thickness.

  blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/import_kunoichi_made_top.py -- [obj=reference/game/kunoichi/md-made/drape-a-600.obj] [--save]
      [render=<folder>] [--tag-only  (only write KN_Piece and KN_Side on the workbench's KN_Top and KN_TopBands, keeping
      their weights: the build is deterministic, so the faces are the same, checked by count and position)]

- KN_Top: the two panels (tag 1), welded where MD sewed them (each side dart, the straps' ends at the nape), a sheet
  T_PANEL thick with a rounded lip on every edge (meshlib.thick_sheet).
- KN_TopBands: the two neckline bands with their collars, the two hem bands and the back band (tag 3), BAND_T thick
  with a rounded lip: a binding is cloth folded on itself, so twice the panel's thickness and more.
- The wrap: her left side lies over her right. Thickness goes outward from the drape (the drape is the inner face), so
  where a piece of her left side lies nearer the right side's outer face than CLEAR, it is lifted, fading out over its
  neighbours.
- The 1.0.0.2 top (KN_Top, KN_TopBands from the h92 drape) is kept hidden in collection v2_KN_Top. The cords and the
  bow (KN_TopCords, KN_TopBow) were fitted to it and stay as they are until they are rebuilt for this top.
The user, 2026-12-04, on the drape: "that actually looks pretty good. applying proper thickness will probably help a
lot." No texturing until the user and I have discussed it (the satin reads as leather to the user).

Numbers: T_PANEL 1.5 mm, BAND_T 3 mm [mine, within the well-made dresses' 1-4 mm between layers and straps of 3.0-3.8 mm,
docs/developer-handbook.md 2026-12-04]; CLEAR 0.5 mm [mine].
"""
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402
import mdlib  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
OBJ = Path(OPT.get("obj", "reference/game/kunoichi/md-made/drape-a-600.obj"))
if not OBJ.is_absolute():
    OBJ = ROOT / OBJ
COLL, MAT = "KN_Clothes", "KN_Clothes"
T_PANEL, BAND_T, LIP, CLEAR = .0015, .003, 4, .0005

PANELS = ["Panel L", "Panel R"]
BANDS = ["Band and collar L", "Band and collar R", "Hem band L", "Hem band R", "Back band"]
OVER = {"Panel L", "Band and collar L", "Hem band L"}           # her left side over her right

rig = bpy.data.objects["Armature"]
rig.data.pose_position = "REST"
bpy.context.view_layer.update()
body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
BV = [body.matrix_world @ v.co for v in body.data.vertices]
BT = BVHTree.FromPolygons(BV, [tuple(p.vertices) for p in body.data.polygons])

V, pieces = mdlib.read_obj(OBJ)
by_name = dict(pieces)
assert set(by_name) == set(PANELS + BANDS), sorted(by_name)
print(f"OUT drape {OBJ.name}: " + ", ".join(f"{n} {len(f)} faces" for n, f in pieces), flush=True)


def neighbours(part):
    nb = defaultdict(set)
    for f in part.faces:
        for k in range(len(f)):
            nb[f[k]].add(f[(k + 1) % len(f)])
            nb[f[(k + 1) % len(f)]].add(f[k])
    return nb


def turn_out(part):
    """Each connected piece wound away from the body (area-weighted), as thick_sheet needs."""
    parent = list(range(len(part.verts)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for f in part.faces:
        for i in f[1:]:
            parent[root(i)] = root(f[0])
    score = defaultdict(float)
    for f in part.faces:
        a, b, c = (part.verts[i] for i in f[:3])
        q = BT.find_nearest((a + b + c) / 3)[0]
        score[root(f[0])] += (b - a).cross(c - a).dot((a + b + c) / 3 - q)
    part.faces = [tuple(reversed(f)) if score[root(f[0])] < 0 else f for f in part.faces]


# --- one sheet, welded where MD sewed: the darts, the straps' ends, each band to its panel and to its hem band ---------
SHEET, piece_ix, NAMES, _, SEAMS = mdlib.garment(V, pieces, BT)
PIECE = [NAMES[i] for i in piece_ix]


def cut_laps(reach=.006):
    """Each band's lapped end lies on the other side's hem band at the bottom edge, sewn along it (drape d): her left
    band over her right hem band, and her right band under her left hem band (under her left panel, out of sight). Of
    two pieces lying on each other only the outer one shows, so the one beneath loses the faces it has under the other:
    no doubled layer to thicken through. Welded and thickened together, the two crossed at 160 places; unwelded and
    lifted apart, the band's end stood 13 mm off and hung below the hem. A face is under the other piece when that piece
    is within `reach` [mine: the drape's layers lie 1-4 mm apart] straight out from it, not beside it."""
    laps = (("Hem band R", "Band and collar L"), ("Band and collar R", "Hem band L"))     # (beneath, on top)
    drop = set()
    for under, over in laps:
        tree = BVHTree.FromPolygons(SHEET.verts, [f for f, n in zip(SHEET.faces, PIECE) if n == over])
        for k, (f, n) in enumerate(zip(SHEET.faces, PIECE)):
            if n != under:
                continue
            c = sum((SHEET.verts[i] for i in f), Vector()) / len(f)
            hit = tree.find_nearest(c, reach)
            if hit[0] is None:
                continue
            gap = abs((hit[0] - c).dot(hit[1]))
            if max(hit[3] ** 2 - gap ** 2, 0) ** .5 < .0015:
                drop.add(k)
    # tidy: the test leaves scattered faces on the cut's ragged edge, each a UV island of its own; each piece beneath
    # keeps only its largest part, and a dropped patch of fewer than KEEP faces goes back
    KEEP = 12
    edge_faces = defaultdict(list)
    for k, f in enumerate(SHEET.faces):
        for j in range(len(f)):
            edge_faces[frozenset((f[j], f[(j + 1) % len(f)]))].append(k)

    def parts(faces):
        faces, seen, out = set(faces), set(), []
        for k0 in faces:
            if k0 in seen:
                continue
            stack, comp = [k0], []
            seen.add(k0)
            while stack:
                k = stack.pop()
                comp.append(k)
                f = SHEET.faces[k]
                for j in range(len(f)):
                    for m in edge_faces[frozenset((f[j], f[(j + 1) % len(f)]))]:
                        if m in faces and m not in seen:
                            seen.add(m)
                            stack.append(m)
            out.append(comp)
        return out
    for under, _ in laps:
        mine = [k for k, n in enumerate(PIECE) if n == under]
        for comp in parts([k for k in mine if k in drop]):
            if len(comp) < KEEP:
                drop.difference_update(comp)
        kept = sorted(parts([k for k in mine if k not in drop]), key=len)
        for comp in kept[:-1]:
            drop.update(comp)
    for under, _ in laps:                                   # each piece beneath must stay a disc (V - E + F = 1)
        F_ = [SHEET.faces[k] for k, n in enumerate(PIECE) if n == under and k not in drop]
        E_ = {frozenset((f[j], f[(j + 1) % len(f)])) for f in F_ for j in range(len(f))}
        V_ = {i for f in F_ for i in f}
        print(f"OUT laps: {under} after the cut: {len(F_)} faces, V-E+F {len(V_) - len(E_) + len(F_)}", flush=True)
    counts = defaultdict(int)
    for k in drop:
        counts[PIECE[k]] += 1
    SHEET.faces = [f for k, f in enumerate(SHEET.faces) if k not in drop]
    PIECE[:] = [n for k, n in enumerate(PIECE) if k not in drop]
    # the two hem bands now meet at one point, the band's bottom corner where the lap's seam starts: a pinch that made
    # them one UV island and not a disc. They are sewn nowhere to each other, so her right one gets its own vertex there.
    use = defaultdict(set)
    for f, n in zip(SHEET.faces, PIECE):
        for i in f:
            use[i].add(n)
    pinch = {i: None for i, ns in use.items() if {"Hem band L", "Hem band R"} <= ns}
    for i in pinch:
        pinch[i] = len(SHEET.verts)
        SHEET.verts.append(SHEET.verts[i].copy())
    SHEET.faces = [tuple(pinch.get(i) or i for i in f) if n == "Hem band R" else f for f, n in zip(SHEET.faces, PIECE)]
    counts["hem bands unpinched at"] = len(pinch)
    return dict(counts)


print(f"OUT laps: faces cut from the piece beneath {cut_laps()}", flush=True)
turn_out(SHEET)
print(f"OUT welded sheet: {len(SHEET.verts)} vertices, {len(SHEET.faces)} faces, {len(SEAMS)} seam edges", flush=True)


on_band = set()
for f, n in zip(SHEET.faces, PIECE):
    if n in BANDS:
        on_band.update(f)
THICK = np.array([BAND_T if i in on_band else T_PANEL for i in range(len(SHEET.verts))])


# --- the wrap: lift her left side's pieces off the right side's outer face ------------------------------------------
def lift_over(rounds=5, spread=6):
    under = [(BVHTree.FromPolygons(SHEET.verts, [f for f, n in zip(SHEET.faces, PIECE) if n not in OVER and n in names]), t)
             for names, t in ((PANELS, T_PANEL), (BANDS, BAND_T))]
    idx = sorted({i for f, n in zip(SHEET.faces, PIECE) if n in OVER for i in f})
    S = set(idx)
    nb = neighbours(SHEET)
    total = np.zeros(len(SHEET.verts))
    for _ in range(rounds):
        N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
        need = np.zeros(len(SHEET.verts))
        for i in idx:
            v = SHEET.verts[i]
            for tree, t in under:
                hit = tree.find_nearest(v, t + CLEAR + .002)
                if hit[0] is None:
                    continue
                gap = (v - hit[0]).dot(N[i])
                lateral = max(hit[3] ** 2 - gap ** 2, 0) ** .5
                if gap > -.004 and lateral < max(.001, abs(gap)):  # under it, not beside it across a shared seam
                    need[i] = max(need[i], t + CLEAR - gap)
        for _ in range(spread):                                   # fade it out over the neighbours
            need = np.array([max(need[i], .6 * max((need[j] for j in nb[i]), default=0)) if i in S else 0
                             for i in range(len(need))])
        for i in idx:
            if need[i] > 0:
                SHEET.verts[i] = SHEET.verts[i] + N[i] * need[i]
                total[i] += need[i]
    return int((total > 0).sum()), 1000 * total.max(), total


nl, mx, LIFT = lift_over()
where = [SHEET.verts[i] for i in np.argsort(-LIFT)[:3]]
print(f"OUT wrap: her left side lifted at {nl} vertices, most {mx:.2f} mm (at " +
      ", ".join(f"x {100 * q.x:+.1f} y {100 * q.y:+.1f} z {100 * q.z + .68:.1f}" for q in where) + " cm)", flush=True)

SHEET.tags = [3 if n in BANDS else 1 for n in PIECE]
def smooth_normals(rounds=4):
    """The sheet's vertex normals, each averaged with its neighbours' `rounds` times: the thickness goes out along
    these. Along a seam MD's cloth crumples a little against the frozen hem band, and raw normals there swing enough
    that the outer face's step from the 1.5 mm panel to the 3 mm band showed as a ridge of spikes [mine]."""
    N = mdlib.vertex_normals(SHEET.verts, SHEET.faces)
    nb = neighbours(SHEET)
    for _ in range(rounds):
        N = [(N[i] + sum((N[j] for j in nb[i]), Vector()) / max(len(nb[i]), 1)).normalized() for i in range(len(N))]
    return N


THICK_PART, SIDE = ml.thick_sheet(SHEET, THICK, LIP, normals=smooth_normals())


def subset(part, tag):
    keep = [k for k, t in enumerate(part.tags) if t == tag]
    used = sorted({i for k in keep for i in part.faces[k]})
    remap = {o: j for j, o in enumerate(used)}
    q = ml.Part()
    q.verts = [part.verts[i] for i in used]
    q.faces = [tuple(remap[i] for i in part.faces[k]) for k in keep]
    q.tags = [tag] * len(keep)
    q.piece = [NAMES.index(PIECE[part.src[k]]) for k in keep]    # the MD pattern piece each face came from
    q.side = [SIDE[k] for k in keep]                            # 0 outer, 1 inner, 2 the rounded edge
    return q


TOP_T, BND_T = subset(THICK_PART, 1), subset(THICK_PART, 3)


def write_tags(o, part):
    """KN_Piece (the pattern piece, index into NAMES) and KN_Side (0 outer, 1 inner, 2 lip) per face: the UV stage cuts
    between pieces and between sides, and gives each side its own density (tools/uv_kunoichi.py)."""
    for attr, vals in (("KN_Piece", part.piece), ("KN_Side", part.side)):
        a = o.data.attributes.get(attr) or o.data.attributes.new(attr, "INT", "FACE")
        a.data.foreach_set("value", vals)
    print(f"OUT {o.name}: pieces " + ", ".join(f"{NAMES[k]} {part.piece.count(k)}" for k in sorted(set(part.piece))) +
          f"; sides outer {part.side.count(0)}, inner {part.side.count(1)}, lip {part.side.count(2)}", flush=True)


if "--tag-only" in ARGS:
    for name, part in (("KN_Top", TOP_T), ("KN_TopBands", BND_T)):
        o = bpy.data.objects[name]
        assert len(o.data.polygons) == len(part.faces), (name, len(o.data.polygons), len(part.faces))
        P = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices])
        dev = np.abs(P - np.array([tuple(v) for v in part.verts])).max()
        assert dev < 1e-5, (name, dev)                            # the same mesh, vertex for vertex
        write_tags(o, part)
    if "--save" in ARGS:
        bpy.ops.wm.save_mainfile()
        print("OUT saved", flush=True)
    sys.exit(0)
PIECE_TREES = {n: BVHTree.FromPolygons(SHEET.verts, [f for f, m in zip(SHEET.faces, PIECE) if m == n]) for n in set(PIECE)}

# --- keep the 1.0.0.2 pieces, hidden ----------------------------------------------------------------------------------
old = bpy.data.collections.get("v2_KN_Top")
if old is None:
    old = bpy.data.collections.new("v2_KN_Top")
    bpy.context.scene.collection.children.link(old)
for n in ("KN_Top", "KN_TopBands"):
    o = bpy.data.objects.get(n)
    if o is None:
        continue
    if "v2_" + n in bpy.data.objects:                             # a rerun: the old pieces are already kept
        bpy.data.objects.remove(o)
        continue
    for c in list(o.users_collection):
        c.objects.unlink(o)
    old.objects.link(o)
    o.name = "v2_" + n
    o.hide_render = o.hide_viewport = True
old.hide_render = old.hide_viewport = True

objs = {}
for name, part in (("KN_Top", TOP_T), ("KN_TopBands", BND_T)):
    o, tris = ml.make_object(name, part, COLL, MAT, tag_attr="KN_Region")
    write_tags(o, part)
    o.parent = rig
    md = o.modifiers.new("Armature", "ARMATURE")
    md.object = rig
    objs[name] = o
    print(f"OUT {name}: {tris} triangles", flush=True)

# --- checks -----------------------------------------------------------------------------------------------------------
meshes = {n: ml.world_mesh(o, True) for n, o in objs.items()}
own, pairs = ml.crossings(meshes)
print(f"OUT crossings: self {own}; between {pairs}", flush=True)
if "where" in OPT:                                                  # where the crossings are, in 2 cm cells
    (va, fa), (vb, fb) = meshes["KN_Top"], meshes["KN_TopBands"]
    ta, tb = BVHTree.FromPolygons(va, fa), BVHTree.FromPolygons(vb, fb)
    cells = defaultdict(int)
    for i, j in ta.overlap(tb):
        pa = {tuple(round(c, 6) for c in va[k]) for k in fa[i]}
        if pa & {tuple(round(c, 6) for c in vb[k]) for k in fb[j]}:
            continue                                              # touching at the seam, not crossing
        q = sum((va[k] for k in fa[i]), Vector()) / 3
        r = sum((vb[k] for k in fb[j]), Vector()) / 3
        na = min(PIECE_TREES, key=lambda n_: PIECE_TREES[n_].find_nearest(q)[3] if n_ in PANELS else 9)
        nb_ = min(PIECE_TREES, key=lambda n_: PIECE_TREES[n_].find_nearest(r)[3] if n_ in BANDS else 9)
        cells[(round(q.x * 50) * 2, round(q.y * 50) * 2, round((q.z + .0068) * 50) * 2, na, nb_)] += 1
    for k, c in sorted(cells.items(), key=lambda kv: -kv[1])[:12]:
        print(f"OUT crossing cell x {k[0]:+d} y {k[1]:+d} pack z {k[2]} cm, {k[3]} with {k[4]}: {c}")
for n, o in objs.items():
    off = ml.skin_offsets([o.matrix_world @ v.co for v in o.data.vertices], BT)
    print(f"OUT {n} off the skin: min {off.min():.1f} mm, p5 {np.percentile(off, 5):.1f}, median {np.median(off):.1f}")

if "--save" in ARGS:
    bpy.ops.wm.save_mainfile()
    print("OUT saved", flush=True)

if "render" in OPT:
    OUT = Path(OPT["render"])
    OUT.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    shown = {body} | set(objs.values())
    cols = {"KN_Top": (0.78, 0.10, 0.11, 1), "KN_TopBands": (0.92, 0.92, 0.90, 1)}
    for n, o in objs.items():
        m = bpy.data.materials.new("clay_" + n)
        m.diffuse_color = cols[n]
        o.data.materials.clear()
        o.data.materials.append(m)
    skin = bpy.data.materials.new("clay_skin")
    skin.diffuse_color = (0.72, 0.58, 0.50, 1)
    body.data.materials.clear()
    body.data.materials.append(skin)
    for o in scene.objects:
        o.hide_render = o not in shown
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type = "STUDIO", "MATERIAL"
    sh.show_cavity = True
    sh.show_shadows = True
    res = int(OPT.get("res", 900))
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("MT_Cam", bpy.data.cameras.new("MT_Cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    VIEWS = {"front": ((0, 0, 1.41), (0, 1, 0.05), 0.42), "q_left": ((0, 0, 1.41), (0.75, 1, 0.1), 0.42),
             "side": ((0, 0, 1.41), (1, 0.05, 0.05), 0.42), "back": ((0, 0, 1.41), (0, -1, 0.1), 0.42),
             "neck": ((0, 0.0, 1.53), (0.5, 1, 0.45), 0.22), "nape": ((0, -0.02, 1.53), (0.35, -1, 0.35), 0.22),
             "corner": ((-0.072, 0.125, 1.293), (0.2, 1, 0.15), 0.06), "corner_r": ((0.072, 0.125, 1.293), (-0.2, 1, 0.15), 0.06),
             "edge": ((0.03, 0.10, 1.47), (0.6, 1, 0.3), 0.08)}
    for name, (t, d, s) in VIEWS.items():
        d = Vector(d).normalized()
        cam.location = Vector(t) + d * 3
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cam.data.ortho_scale = s
        cam.data.clip_start, cam.data.clip_end = 0.1, 10
        cam.scale = (-1, 1, 1)                                     # the game's handedness
        scene.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)
    print("OUT rendered", OUT, flush=True)
