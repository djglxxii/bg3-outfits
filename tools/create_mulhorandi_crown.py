"""Mulhorandi Priestess Outfit, stage 3: the crown on HUM_F's heads (objects.md rows 14-15). One solid piece.

- The band takes its line and its fit from our own Aerobics headband (`AER_Headband` in the ignored workbench), which was
  fitted to the 31 heads that wear HUM_F's fit and passed in game: the same centre line round the head and the same inner
  surface, as a brass band BAND_H tall and BAND_T thick.
- The two plumes are blades that grow out of the band's top edge at the front, in the band's own thickness, curve and
  lean where each stands (the user, 2026-12-01: they met the band at another angle and jutted out), upright above that,
  side by side, each leaning PLUME_SPLAY outward. On top of the band, not behind it [mine]: behind, a blade 2 mm thick
  would sit in the forehead just above the band.
- Everything follows the head bone. A mesh on one bone loses its weights in Divine (accessories.md §5), so the export
  has to give one hidden vertex a trace of a second bone, as the Y2K glasses do.

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/create_mulhorandi_crown.py -- [--render <absolute folder>] [--save]
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from mulhorandi_lib import *  # noqa: E402,F401,F403

OUT = ROOT / "reference/game/workbench/mulhorandi-priestess-crown.blend"
HEADS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
BAND_H, BAND_T = .030, .0020                                      # the band's height and thickness [source: about 3 cm; thickness mine]
SEG = 96
PLUME_H, PLUME_W, PLUME_X = .235, .036, .023                      # a plume's height above the band, its widest, and its middle off the centre line [source: about as tall as the head, side by side; mine]
FOOT_IN = .0015                                                   # a plume's foot is set this far down into the band, a tab soldered into a slot, and closed; it stood open on the band's top edge (the garment review, 2026-12-06) [mine]
LEAN_FADE = .25                                                   # a plume leaves the band at the band's lean and is upright by this share of its height [mine]
PLUME_SPLAY = math.radians(4)                                     # each leans this far outward [source: a slight V; mine]

before = set(bpy.data.objects)
with bpy.data.libraries.load(str(ROOT / "reference/game/workbench/aerobics.blend")) as (src, dst):
    dst.objects = ["AER_Headband"]
hb = dst.objects[0]
HB = np.array([tuple(hb.matrix_world @ v.co) for v in hb.data.vertices])
for o in set(bpy.data.objects) - before:
    bpy.data.objects.remove(o)
CX, CY = HB[:, 0].mean(), HB[:, 1].mean()
ang = np.arctan2(HB[:, 1] - CY, HB[:, 0] - CX)
rad = np.hypot(HB[:, 0] - CX, HB[:, 1] - CY)
print(f"OUT Aerobics headband: {len(HB)} v, axis ({CX:.3f}, {CY:.3f}), z {HB[:, 2].min():.3f}..{HB[:, 2].max():.3f}, radius {rad.min():.3f}..{rad.max():.3f}")


def line(theta):
    """The headband's inner face at angle theta: its middle (radius, height) and the direction across it, from the
    vertices within 4 degrees."""
    d = np.abs((ang - theta + math.pi) % (2 * math.pi) - math.pi)
    sel = d < math.radians(4)
    r, z = rad[sel], HB[sel, 2]
    inner = r < np.percentile(r, 35)                              # the inner face's share of the ring's section
    k = np.polyfit(z[inner], r[inner], 1)                         # radius as a line in height: the face leans with the skull
    zc = (z.min() + z.max()) / 2
    return np.polyval(k, zc), zc, k[0]


TH = math.pi / 2 + np.arange(SEG) * 2 * math.pi / SEG             # column 0 at the front (+y)
LINE = np.array([line(t) for t in TH])
for _ in range(2):
    LINE = (np.roll(LINE, 1, 0) + 2 * LINE + np.roll(LINE, -1, 0)) / 4


def band_point(i, h, depth):
    """A point of the band at column i, h up its face from the middle, `depth` out from the inner face."""
    r0, zc, slope = LINE[i % SEG]
    across = np.array((slope, 1.0)) / math.hypot(slope, 1)        # (radial, up) along the face
    out = np.array((across[1], -across[0]))                       # square to it, away from the head
    r, z = r0 + across[0] * h + out[0] * depth, zc + across[1] * h + out[1] * depth
    return np.array((CX + r * math.cos(TH[i % SEG]), CY + r * math.sin(TH[i % SEG]), z))


def line_at(theta):
    """LINE between its columns: (radius, height, slope) of the band's inner face at any angle."""
    x = ((theta - math.pi / 2) / (2 * math.pi / SEG)) % SEG
    i, f = int(math.floor(x)), x - math.floor(x)
    return (1 - f) * LINE[i % SEG] + f * LINE[(i + 1) % SEG]


def band_at(theta, h, depth):
    """band_point at any angle."""
    r0, zc, slope = line_at(theta)
    across = np.array((slope, 1.0)) / math.hypot(slope, 1)
    out = np.array((across[1], -across[0]))
    r, z = r0 + across[0] * h + out[0] * depth, zc + across[1] * h + out[1] * depth
    return np.array((CX + r * math.cos(theta), CY + r * math.sin(theta), z))


def crown(name):
    hs = np.linspace(-BAND_H / 2, BAND_H / 2, 5)
    V = [band_point(i, h, d) for d in (BAND_T, 0) for h in hs for i in range(SEG)]
    T = [("crown_band", i / SEG, (h + BAND_H / 2) / BAND_H) for d in (BAND_T, 0) for h in hs for i in range(SEG)]
    n, m = SEG, len(hs)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    b = n * m
    F += [(b + j * n + i, b + (j + 1) * n + i, b + (j + 1) * n + (i + 1) % n, b + j * n + (i + 1) % n) for j in range(m - 1) for i in range(n)]
    F += [(e * n + i, b + e * n + i, b + e * n + (i + 1) % n, e * n + (i + 1) % n) for e in (0, m - 1) for i in range(n)]
    band_v = len(V)
    # the plumes: leaf-shaped blades that grow out of the band's top edge where each stands. A plume's foot is the band's
    # own section there (its curve round the head, its thickness, its lean), so the two faces run on without a step; the
    # lean eases to upright over the first LEAN_FADE of the height, and the blade keeps the band's curve all the way up.
    rows, nw = 24, 5
    for sx in (1, -1):
        r0 = LINE[0][0]
        tc = math.pi / 2 - sx * PLUME_X / r0                      # the angle round the head where this plume stands
        e_r = np.array((math.cos(tc), math.sin(tc), 0.0))
        foot = band_at(tc, BAND_H / 2, BAND_T / 2)
        slope = line_at(tc)[2]
        lean0 = math.atan(slope)                                  # the band's face leans this far from upright there
        base, c = len(V), np.zeros(3)
        for k in range(rows + 1):
            t = k / rows
            half = PLUME_W / 2 * (.55 + .45 * math.sin(math.pi * min(t / .30, 1) / 2)) * (1 - max(t - .30, 0) / .70) ** .85 if t < 1 else 0
            half = max(half, .0006)
            for depth in (BAND_T, 0):
                for q in range(nw):
                    w = half * (1 - 2 * q / (nw - 1))             # from the side toward -x to the side toward +x at the front
                    sec = band_at(tc + w / r0, BAND_H / 2 - (FOOT_IN if k == 0 else 0), depth) - foot
                    V.append(foot + sec + c + np.array((sx * math.tan(PLUME_SPLAY) * t * PLUME_H, 0, 0)))
                    T.append(("plume", t, .5 - w / PLUME_W))
            f = min(t / LEAN_FADE, 1)
            lean = lean0 * (1 - f * f * (3 - 2 * f))
            c = c + PLUME_H / rows * (math.cos(lean) * np.array((0, 0, 1.0)) + math.sin(lean) * e_r)
        for k in range(rows):
            a0, a1 = base + k * 2 * nw, base + (k + 1) * 2 * nw
            for q in range(nw - 1):
                F += [(a0 + q, a0 + q + 1, a1 + q + 1, a1 + q), (a0 + nw + q + 1, a0 + nw + q, a1 + nw + q, a1 + nw + q + 1)]
            F += [(a0 + nw, a0, a1, a1 + nw), (a0 + nw - 1, a0 + 2 * nw - 1, a1 + 2 * nw - 1, a1 + nw - 1)]
        tip = base + rows * 2 * nw
        F.append(tuple(base + q for q in range(nw)) + tuple(base + nw + q for q in range(nw - 1, -1, -1)))     # the foot closed, inside the band
        F += [(tip + q, tip + q + 1, tip + nw + q + 1, tip + nw + q) for q in range(nw - 1)]
        print(f"OUT plume {'left' if sx > 0 else 'right'}: foot on the band's top edge at {math.degrees(tc - math.pi / 2):+.1f} deg round the head, "
              f"leaning {math.degrees(lean0):+.1f} deg with the band there, upright from {1000 * LEAN_FADE * PLUME_H:.0f} mm up")
    o = mesh(name, V, F)
    set_uv(o, T)
    for p_ in o.data.polygons:
        p_.use_smooth = max(p_.vertices) < band_v
    W = np.zeros((len(V), len(GROUPS)))
    W[:, GI["Head_M"]] = 1
    weight(o, W)
    o["part"] = "crown"
    P = co(o)
    print(f"OUT {name}: {len(P)} v; band z {P[:band_v, 2].min():.3f}..{P[:band_v, 2].max():.3f}, {BAND_H * 1000:.0f} mm tall; plumes to z {P[:, 2].max():.3f}, "
          f"{1000 * PLUME_W:.0f} mm at the widest, middles {2000 * PLUME_X:.0f} mm apart at the band")
    return o, band_v


CROWN, BAND_V = crown("MP_Crown")
heads = sorted(HEADS.glob("*_F_NKD_Head_*.gltf"))               # for the review render; the fit to all 31 is the Aerobics band's (a first check here counted the ears and is gone)

if "--save" in ARGS:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
    print("OUT saved", OUT)

if RENDER:
    RENDER.mkdir(parents=True, exist_ok=True)
    shown = [CROWN]
    head = next((p for p in heads if "HUM_F_NKD_Head_A" in p.name), heads[0] if heads else None)
    if head:
        bpy.ops.import_scene.gltf(filepath=str(head))
        for ob in bpy.context.selected_objects:
            if ob.type == "MESH":
                ob.data.materials.clear()
                m = bpy.data.materials.new("skin")
                m.diffuse_color = (.72, .5, .4, 1)
                ob.data.materials.append(m)
                for p in ob.data.polygons:
                    p.material_index = 0
                shown.append(ob)
    for ob, c in ((CROWN, (.78, .62, .26)), (body, (.72, .5, .4))):
        ob.data.materials.clear()
        m = bpy.data.materials.new(ob.name)
        m.diffuse_color = (*c, 1)
        ob.data.materials.append(m)
        for p in ob.data.polygons:
            p.material_index = 0
    shown.append(body)
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling = "STUDIO", "MATERIAL", True, False
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"
    scene.render.resolution_x, scene.render.resolution_y = 460, 760
    for o in scene.objects:
        o.hide_render = o not in shown
    for v, d in dict(front=(0, 1, 0), q=(.7, .7, .1), left=(1, 0, 0), back=(0, -1, 0)).items():
        cam.data.ortho_scale = .78
        d = Vector(d).normalized()
        cam.location = Vector((0, 0, 1.66)) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(RENDER / f"crown_{v}.png")
        bpy.ops.render.render(write_still=True)
