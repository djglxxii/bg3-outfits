"""Kunoichi skirt, redone (2026-12-05): a front panel hanging between the legs and a back half-skirt, each on a drawstring
channel, drafted flat and draped in Marvelous Designer.

  tools\\bin\\blender.cmd --background reference/game/workbench/kunoichi.blend --python-exit-code 1
      --python tools/kunoichi_md_skirt.py -- prep            the avatar and the four pieces (OBJs + outlines.json)
  python tools/kunoichi_md_skirt.py drape [tag=a] [pd=6] [steps=100,300,600] [dry=1]
                                                             MD: put on, sew, satin, channels frozen, settle, save
  python tools/kunoichi_md_skirt.py measure [tag=a]          each piece at each saved frame (mdsew.measure_drape)

The design (agreed with the user 2026-12-05; docs/validation.md, Kunoichi 1.0.0.12 notes): the first skirt (four
pointed panels, a tassel on each point) read in game as "a jester's costume". The example is the Eternal Queen dress
(qmdrss, Skirbie; studied, never copied): a narrow front panel that hangs between the legs on cloth physics, sides open.
The user's picks: the rear a back half-skirt from hip bone to hip bone, the front panel to the stocking tops, straight
hems; wind on both panels. Source picture: projects/kunoichi/reference/source/source-skirt-2.jpg.

Pieces (each a flat pattern; its OBJ places it round her hips with the pattern as its UVs, metres):
- front_casing, back_casing: the white channels the sash cord runs through, on her hips (frozen in MD: what holds the
  skirt);
- front: the front panel, sewn to its channel's lower edge, a trapezoid narrowing to the hem;
- back: the back half-skirt, sewn to its channel, an annular sector (an A-line flare) from her left hip round the back
  to her right hip.
Each panel is cut GATHER wider at its top than its channel, so the cord gathers it. Between the front panel's edges and the half-skirt's ends the hip is open on each side; the cord shows there and ties
in a bow at her left hip (built later on the drape, as the top's cords).

Numbers: [measured] on the workbench, [Eternal] the Queen dress's HUM_F panels, [mine] my choice.
Blender axes: +x her left, +y front, z up, metres; angle a about the hips' centre (0, CY): front 90 deg, her left 0.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
D = ROOT / "reference/game/kunoichi/md-skirt"

SOLE = .0068
Z_TOP, Z_SEAM = 1.095, 1.065     # the channel's top and its seam with the panels: 30 mm [mine; the old belt's top 1.110, measured].
                                 # 20 mm (drapes a-e) left the half-skirt 8.7 mm inside the tape line under it; 30: 6.0 (drape f)
Z_HEM = .779                     # the stocking tops [measured: KN_Legging's top at the front]
FRONT_HALF = .100                # the front panel's half-width at its channel [Eternal: 22 cm at the hip; mine 20]
FRONT_NARROW = .030              # the panel narrows by this to its hem [Eternal: 22 -> 16 cm over its full length; mine]
BACK_FROM = math.radians(15)     # the half-skirt's ends: 15 deg in front of the side line on each side [mine]
BACK_FLARE = 1.35                # hem length / top length of the half-skirt [mine]. Ungathered it needs about 1.32 for its hem to
                                 # clear the hips (1.15 gave 576 mm against about 660); gathered 15% at 1.15 (drape d) its folds sat
                                 # 10.4 mm inside the tape line under the channel
BACK_RISE = .030                 # the back channel lifted by this at the centre back, falling to 0 at the side lines (a drawstring on a
                                 # tipped pelvis lies in a tilted plane); the front stays. In game (1.0.0.13) the user saw the cleft over
                                 # the back channel and asked that it "just barely cover the buttocks crack": the midline groove is 23 mm
                                 # deep under the hull at the old top (1.095), 4 mm at 1.125 [measured, ray-cast from behind]
OFF_CHANNEL = .004               # the channel off the body and brief [mine]
OFF_TOP = .002                   # the channel's top edge off the hull at its own height [mine]: with OFF_CHANNEL and the hull of
                                 # the band 10 mm under it, the ends stood 13-15 mm off the hip (the reviewer: "curl outward like
                                 # a stiff cuff", 1.0.0.14's first drape)
TOP_BAND = .004                  # that hull taken from this far under the top edge [mine; was .010]
GATHER = 1.15                    # each panel's top edge against its channel: a drawstring gathers what it runs through [mine]
STEP = .004                      # outline points every 4 mm (patternlib.md_outline)
ORDER = ["front_casing", "front", "back_casing", "back"]
NAMES = {"front_casing": "Front channel", "front": "Front panel", "back_casing": "Back channel", "back": "Back half-skirt"}
SEAMS = [("front", "tl", "tr", "front_casing", "bl", "br"),       # each panel's top edge to its channel's lower edge
         ("back", "tl", "tr", "back_casing", "bl", "br")]
BACK_GATHER = 1.0                # the half-skirt is not gathered (drape f, the user's pick 2026-12-05: "go ahead with F")
OPT = {}                         # prep options: back_gather=<factor> (BACK_GATHER), back_flare=<hem/top> (BACK_FLARE), channel_mm,
                                 # back_rise=<m> (BACK_RISE)
FABRIC = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Woven_Satin_1.zfab"   # the top's satin


def write_obj(path, V, F, UV, name):
    """V in Blender metres -> MD frame (x, z, y); the swap mirrors, so faces are reversed (tools/kunoichi_md_top.py)."""
    lines = [f"o {name}", f"g {name}"]
    lines += [f"v {p[0]:.6f} {p[2]:.6f} {p[1]:.6f}" for p in V]
    if UV is not None:
        lines += [f"vt {u:.6f} {v:.6f}" for u, v in UV]
        lines += ["f " + " ".join(f"{i + 1}/{i + 1}" for i in f[::-1]) for f in F]
    else:
        lines += ["f " + " ".join(str(i + 1) for i in f[::-1]) for f in F]
    path.write_text("\n".join(lines) + "\n")


# ===================================================================================================== Blender: prep ===
def prep():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree

    D.mkdir(parents=True, exist_ok=True)
    global Z_SEAM
    Z_SEAM = Z_TOP - float(OPT.get("channel_mm", 1000 * (Z_TOP - Z_SEAM))) / 1000   # channel_mm=<height>
    rig = bpy.data.objects["Armature"]
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def world(o, keep=None):
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        V = [o.matrix_world @ v.co for v in m.vertices]
        F = [tuple(p.vertices) for p in m.polygons if keep is None or keep(p, m)]
        e.to_mesh_clear()
        return V, F

    body = bpy.data.objects["HUM_F_NKD_Body_A_Mesh"]
    arm_groups = {g.index for g in body.vertex_groups
                  if any(k in g.name for k in ("Arm", "Elbow", "Wrist", "Hand", "Finger", "Thumb", "Index", "Middle",
                                                "Ring", "Pinky", "Clavicle", "Scapula", "Shoulder"))}
    armw = np.zeros(len(body.data.vertices))
    for v in body.data.vertices:
        armw[v.index] = sum(g.weight for g in v.groups if g.group in arm_groups)
    print("OUT arm groups:", sorted(g.name for g in body.vertex_groups if g.index in arm_groups)[:12], "...", flush=True)

    V, F = [], []
    for name, keep in (("HUM_F_NKD_Body_A_Mesh", lambda p, m: max(armw[i] for i in p.vertices) < .3),
                       ("KN_Brief", None), ("KN_Legging", None), ("KN_LegPiping", None)):
        v_, f_ = world(bpy.data.objects[name], keep)
        b = len(V)
        V += v_
        F += [tuple(b + i for i in f) for f in f_]
    keepf = [f for f in F if all(.40 <= V[i].z <= 1.30 for i in f)]
    used = sorted({i for f in keepf for i in f})
    re = {o: n for n, o in enumerate(used)}
    AV = [V[i] for i in used]
    AF = [tuple(re[i] for i in f) for f in keepf]
    write_obj(D / "avatar.obj", AV, AF, None, "avatar")
    print(f"OUT avatar {len(AV)} vertices, {len(AF)} faces, z {min(v.z for v in AV):.3f}..{max(v.z for v in AV):.3f}",
          flush=True)
    tree = BVHTree.FromPolygons(AV, AF)

    # the hips' centre: the torso's front and back mid-way, at the channel
    sl = [v for v in AV if abs(v.z - 1.0) < .01 and abs(v.x) < .12]
    CY = (max(v.y for v in sl) + min(v.y for v in sl)) / 2
    print(f"OUT hips' centre y {100 * CY:.1f} cm", flush=True)

    def r(a, z):
        d = Vector((math.cos(a), math.sin(a), 0))
        o = Vector((0, CY, z)) + d * .6
        h = tree.ray_cast(o, -d, .6)
        return (h[0] - Vector((0, CY, z))).length if h[0] is not None else 0.0

    def env(a, z0, z1, n=24):
        return max(r(a, z) for z in np.linspace(z0, z1, n))

    def pt(a, z, R):
        return Vector((R * math.cos(a), CY + R * math.sin(a), z))

    # the channel's radius round her hips: a drawstring pulled round the hips is taut, so it lies on the section's
    # convex hull (a tape measure's path), bridging every hollow, plus OFF_CHANNEL. Drape c set it OFF_CHANNEL off the
    # skin at each angle: it dipped 2.6 cm into the hollow above the cleft and the half-skirt followed it down (the
    # user: "Why would the rear panel follow the buttocks crease exactly?"; the Eternal dress dips 1.1-1.4 cm there).
    RISE = float(OPT.get("back_rise", BACK_RISE))

    def lift(a):
        """The back channel's rise at angle a: RISE at the centre back, 0 at and in front of the side lines, leaving
        them level (squared: max(0, -sin) put a corner in the edge there, and MD traced the channel's seam as three
        lines that the half-skirt's one line could not be sewn to)."""
        return RISE * max(0.0, -math.sin(a)) ** 2

    def zs(a):
        return Z_SEAM + lift(a)

    def zt(a):
        return Z_TOP + lift(a)
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    def hull_of(z_lo, z_hi, n=5):
        """The convex hull (x, y) of the body's section between z_lo(a) and z_hi(a): the outer surface ray-cast every
        half degree at n heights (the body's vertices alone are too sparse in a band under about 10 mm: the hull dipped
        5 mm under the skin and the channel's top edge went wavy)."""
        sec = set()
        for a in np.radians(np.arange(-180, 180, .5)):
            for z in np.linspace(z_lo(a), z_hi(a), n):
                R = r(a, z)
                if R > 0:
                    sec.add((R * math.cos(a), CY + R * math.sin(a)))
        sec = sorted(sec)
        lo, hi = [], []
        for q in sec:
            while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
                lo.pop()
            lo.append(q)
        for q in reversed(sec):
            while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0:
                hi.pop()
            hi.append(q)
        return lo[:-1] + hi[:-1]

    def hull_r(hull, a):
        d = (math.cos(a), math.sin(a))
        best = 0.0
        for p_, q_ in zip(hull, hull[1:] + hull[:1]):
            ex, ey = q_[0] - p_[0], q_[1] - p_[1]
            den = d[0] * ey - d[1] * ex
            if abs(den) < 1e-12:
                continue
            t = ((p_[0]) * ey - (p_[1] - CY) * ex) / den
            u = ((p_[0]) * d[1] - (p_[1] - CY) * d[0]) / den
            if t > 0 and -1e-9 <= u <= 1 + 1e-9:
                best = max(best, t)
        return best
    # the seam's row on the hull of the band from 15 mm under it to 10 mm over it (the panels hang from it, clear of the
    # seat); the channel's top edge on the hull at its own height, so the channel narrows to the waist as a channel
    # does, instead of standing off the small of the back (a band of one radius, set by the seat under it: 27 mm off
    # the skin at the centre back's top, 2026-12-05)
    AS = np.radians(np.arange(-200, 181, 1.0))
    H_SEAM = hull_of(lambda a: zs(a) - .015, lambda a: zs(a) + .010)
    H_TOP = hull_of(lambda a: zt(a) - TOP_BAND, lambda a: zt(a) + .003)
    RC0 = np.array([hull_r(H_SEAM, a) for a in AS])
    RT0 = np.array([hull_r(H_TOP, a) for a in AS])

    def smooth_deg(R, sig):
        """R along the angle, smoothed: the hull's corners (where it leaves the seat's lobes to bridge the cleft) put
        corners in the leaning channel's edges, and MD traced its seam as three lines, which the half-skirt's one line
        can't be sewn to without M:N sewing (MD 2025.2 has no AddSeamlinePairGroupPartial)."""
        k = np.exp(-.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2)
        Rp = np.pad(R, 3 * sig, mode="edge")
        w = max(1, sig // 2)
        Rm = np.array([Rp[max(0, i - w):i + w + 1].max() for i in range(len(Rp))])       # a running maximum first, so
        return np.convolve(Rm, k / k.sum(), mode="valid")                                # the smoothing stays outside
    SIG = int(OPT.get("hull_smooth_deg", 6))     # [mine] 10 (max over +-10) left the channels 12-13 mm off the skin
    RC = smooth_deg(RC0, SIG) + OFF_CHANNEL
    RT = smooth_deg(RT0, SIG) + OFF_TOP
    print(f"OUT smoothed {SIG} deg: deepest inside the hull, seam {1000 * (RC0 - RC + OFF_CHANNEL).max():.1f} mm, "
          f"top {1000 * (RT0 - RT + OFF_CHANNEL).max():.1f} mm", flush=True)
    for dg_ in (-175, -160, -90, 0, 15, 48, 90):
        k_ = int(np.argmin(np.abs(AS - math.radians(dg_))))
        a_ = AS[k_]
        print(f"OUT at {dg_:4d} deg: top hull {1000 * RT0[k_]:.0f} placed {1000 * RT[k_]:.0f} skin "
              f"{1000 * r(a_, zt(a_)):.0f} | seam hull {1000 * RC0[k_]:.0f} placed {1000 * RC[k_]:.0f} skin "
              f"{1000 * r(a_, zs(a_)):.0f} mm from the axis", flush=True)
    cb = np.argmin(np.abs(AS + math.pi / 2))
    print(f"OUT channel on the hips' hull: at the centre back the seam {100 * (RC[cb] - OFF_CHANNEL):.1f} cm from the axis "
          f"(skin {100 * env(-math.pi / 2, zs(-math.pi / 2) - .002, zs(-math.pi / 2) + .002, 3):.1f}), the top "
          f"{100 * (RT[cb] - OFF_CHANNEL):.1f} (skin {100 * env(-math.pi / 2, zt(-math.pi / 2) - .002, zt(-math.pi / 2) + .002, 3):.1f})",
          flush=True)

    def rc(a):
        return float(np.interp(a, AS, RC))

    def rct(a):
        return float(np.interp(a, AS, RT))

    # the front panel's top corners: where the channel's x is +-FRONT_HALF
    def angle_at_x(x, lo, hi):
        for _ in range(60):
            mid = (lo + hi) / 2
            if (rc(mid) * math.cos(mid) - x) * (rc(lo) * math.cos(lo) - x) > 0:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2
    a_fl = angle_at_x(FRONT_HALF, math.radians(20), math.radians(90))          # her left
    a_fr = angle_at_x(-FRONT_HALF, math.radians(90), math.radians(160))        # her right
    a_bl, a_br = BACK_FROM, math.pi - BACK_FROM - 2 * math.pi                   # round the back: 15 -> -195 deg

    def arc(a0, a1, z, n=400, rf=None):
        P = [pt(a, z + lift(a), (rf or rc)(a)) for a in np.linspace(a0, a1, n)]
        return P, float(sum((q - p).length for p, q in zip(P, P[1:])))

    _, Lf = arc(a_fl, a_fr, Z_SEAM)
    _, Lb = arc(a_bl, a_br, Z_SEAM)
    print(f"OUT channel: front {1000 * Lf:.0f} mm (angles {math.degrees(a_fl):.0f} to {math.degrees(a_fr):.0f}), "
          f"back {1000 * Lb:.0f} mm; open hip each side {math.degrees(a_fl - a_bl):.0f} deg", flush=True)

    # the front panel's plane in front of what's under it, and the half-skirt's hem clearance
    y_front = max(r(a, z) * math.sin(a) + CY for a in np.linspace(a_fl, a_fr, 30)
                  for z in np.linspace(Z_HEM, Z_SEAM, 30)) + .012
    H = Z_SEAM - Z_HEM          # the panels' drafted length [mine: hangs from the seam to the stocking tops]
    Hb = H + .015               # the half-skirt goes over the seat [mine]

    def grid(nu, nv, top, bottom, flat):
        """top(u), bottom(u) -> 3D; flat(u, v) -> pattern (m). u 0..1 along the top edge from her left, v 0..1 down."""
        V, UV = [], []
        for j in range(nv + 1):
            v = j / nv
            for i in range(nu + 1):
                u = i / nu
                V.append(top(u).lerp(bottom(u), v))
                UV.append(flat(u, v))
        F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i)
             for j in range(nv) for i in range(nu)]
        return V, UV, F

    def orient(V, UV, F, nu, nv):
        """Mirror the pattern if its turning sense disagrees with the 3D face's outward side (outward = away from the
        hips' axis), so MD's outside is the cloth's outside."""
        f = F[(nv // 2) * nu + nu // 2]
        a, b, c = (V[i] for i in f[:3])
        n3 = (b - a).cross(c - a)
        out = Vector((a.x, a.y - CY, 0))
        ua, ub, uc = (np.array(UV[i]) for i in f[:3])
        n2 = np.cross(ub - ua, uc - ua)
        if (n3.dot(out) > 0) != (n2 > 0):
            mx = max(u for u, _ in UV)
            UV = [(mx - u, v) for u, v in UV]
        return UV

    def norm_uv(UV):
        m = np.array(UV)
        m -= m.min(0)
        return [tuple(q) for q in m]

    pieces = {}
    # channels: a band on her hips, frozen
    for key, a0, a1, L, nu in (("front_casing", a_fl, a_fr, Lf, 60), ("back_casing", a_bl, a_br, Lb, 140)):
        hh = Z_TOP - Z_SEAM
        Ltop = arc(a0, a1, Z_TOP, rf=rct)[1]       # its top edge's own length: the band is a cone's strip

        def c_top(u, a0=a0, a1=a1):
            return pt(a0 + (a1 - a0) * u, zt(a0 + (a1 - a0) * u), rct(a0 + (a1 - a0) * u))

        def c_bot(u, a0=a0, a1=a1):
            return pt(a0 + (a1 - a0) * u, zs(a0 + (a1 - a0) * u), rc(a0 + (a1 - a0) * u))
        # unrolled triangle by triangle, every edge at its 3D length (it leans in to the waist: a contoured band), so
        # the pattern is the placed size
        us = np.linspace(0, 1, nu + 1)
        Tp, Bp = [c_top(u) for u in us], [c_bot(u) for u in us]

        def third(p, q, dp, dq):
            """The point dp from p and dq from q, on the side the strip runs to (+x)."""
            d = np.linalg.norm(q - p)
            x = (dp * dp - dq * dq + d * d) / (2 * d)
            y = math.sqrt(max(dp * dp - x * x, 0.0))
            e = (q - p) / d
            n = np.array([e[1], -e[0]])
            return p + e * x + n * y
        fB, fT = [np.array([0.0, 0.0])], [np.array([0.0, (Tp[0] - Bp[0]).length])]
        for i in range(nu):
            fB.append(third(fB[i], fT[i], (Bp[i + 1] - Bp[i]).length, (Bp[i + 1] - Tp[i]).length))
            fT.append(third(fB[i + 1], fT[i], (Tp[i + 1] - Bp[i + 1]).length, (Tp[i + 1] - Tp[i]).length))

        def c_flat(u, v, fB=fB, fT=fT, nu=nu):
            i = int(round(u * nu))
            q = fT[i] + (fB[i] - fT[i]) * v
            return (float(q[0]), float(q[1]))
        V, UV, F = grid(nu, 5, c_top, c_bot, c_flat)
        pieces[key] = (V, UV, F, nu, 5)
    # the front panel: from the channel's seam straight down to the hem, in front of belly and thighs
    Wt, Wb = GATHER * Lf, GATHER * (2 * FRONT_HALF - FRONT_NARROW)

    def wide(q, k=GATHER):
        """A panel's top edge placed at its cut length, out from its channel about the hips' axis. MD's importer scales
        a piece to the size it is placed at (drape b, placed on the channel: -5 and -10%), which would undo the
        gathering; placed full size, the seam pulls it in to the channel and gathers it."""
        return Vector((q.x * k, CY + (q.y - CY) * k, q.z))

    def f_top(u):
        a = a_fl + (a_fr - a_fl) * u
        return wide(pt(a, Z_SEAM, rc(a)))

    def f_bot(u):
        return Vector((Wb / 2 - Wb * u, max(y_front, CY + (y_front - CY) * GATHER - .01), Z_HEM))  # u 0 at her left (+x)
    V, UV, F = grid(50, 75, f_top, f_bot, lambda u, v: ((u - .5) * (Wt + (Wb - Wt) * v), (1 - v) * H))
    pieces["front"] = (V, UV, F, 50, 75)
    # the back half-skirt: an annular sector; its hem flares out clear of the seat

    Lt = float(OPT.get("back_gather", BACK_GATHER)) * Lb
    FLARE = float(OPT.get("back_flare", BACK_FLARE))
    rho0 = Hb * Lt / (Lt * FLARE - Lt)
    th = Lt / rho0

    def b_top(u):
        a = a_bl + (a_br - a_bl) * u
        return wide(pt(a, zs(a), rc(a)), Lt / Lb)

    R_hem = Lt * FLARE / abs(a_br - a_bl)      # the hem ring at its cut length
    FLOOR = [env(a_bl + (a_br - a_bl) * u, Z_HEM, zs(a_bl + (a_br - a_bl) * u), 16) + .012 for u in np.linspace(0, 1, 141)]
    hem_k = [1.0]

    def b_bot(u):
        a = a_bl + (a_br - a_bl) * u
        return pt(a, Z_SEAM - Hb * .97, max(R_hem * hem_k[0], float(np.interp(u, np.linspace(0, 1, 141), FLOOR))))

    def b_flat(u, v):
        # the hem stays level: the half-skirt is cut longer by the channel's rise toward the centre back (1.0.0.14's
        # first drape lifted the hem with the seam, and the reviewer saw a peak between the thighs)
        a = a_bl + (a_br - a_bl) * u
        rho, ph = rho0 + v * (Hb + lift(a)), (u - .5) * th
        return (rho * math.sin(ph), -rho * math.cos(ph))
    def area(V, F):
        return sum(((V[f[1]] - V[f[0]]).cross(V[f[3]] - V[f[0]]).length + (V[f[1]] - V[f[2]]).cross(V[f[3]] - V[f[2]]).length) / 2
                   for f in F)

    def flat_area(UV, F):
        def tri(a, b, c):
            return abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / 2
        return sum(tri(UV[f[0]], UV[f[1]], UV[f[3]]) + tri(UV[f[2]], UV[f[3]], UV[f[1]]) for f in F)
    # MD's importer scales a piece to the size it is placed at (drape e's first try: +6%, its seam no longer the cut
    # length, so nothing was sewn): size the starting hem so the placed area is the cut area
    lo_k, hi_k = .5, 2.0
    for _ in range(18):
        hem_k[0] = (lo_k + hi_k) / 2
        V, UV, F = grid(70, 25, b_top, b_bot, b_flat)
        if area(V, F) > flat_area(UV, F):
            hi_k = hem_k[0]
        else:
            lo_k = hem_k[0]
    V, UV, F = grid(140, 75, b_top, b_bot, b_flat)
    # placed clear of her seat: each point out along its angle to at least the body under and above it + 12 mm (drape a
    # was ruled straight from the channel to the hem, through the buttocks: a quarter started inside, and MD left the
    # cloth drawn into the cleft)
    for k, q in enumerate(V):
        a = math.atan2(q.y - CY, q.x)
        need = env(a, q.z, zs(a), 10) + .012
        R = math.hypot(q.x, q.y - CY)
        if R < need and q.z < zs(a) - .002:
            V[k] = pt(a, q.z, need)
    pieces["back"] = (V, UV, F, 140, 75)

    outl = {}
    for key, (V, UV, F, nu, nv) in pieces.items():
        UV = norm_uv(orient(V, UV, F, nu, nv))
        ratio = area(V, F) / flat_area(UV, F)
        print(f"OUT {key}: placed area / cut area {ratio:.3f}", flush=True)
        if key in ("front", "back") and abs(ratio - 1) > .01:
            print(f"OUT {key} placed at {100 * (ratio - 1):+.1f}% of its cut area: MD's importer rescales it; the drape "
                  f"sets its shrinkage back (mdsew.shrinkage)", flush=True)
        write_obj(D / f"{key}.obj", V, F, UV, key)
        # the outline from the top-left corner (her left) along the top, down her right edge, the hem, up her left edge
        ring = (list(range(nu + 1)) +
                [j * (nu + 1) + nu for j in range(1, nv + 1)] +
                [nv * (nu + 1) + i for i in range(nu - 1, -1, -1)] +
                [j * (nu + 1) for j in range(nv - 1, 0, -1)])
        corners = {0: "tl", nu: "tr", nv * (nu + 1) + nu: "br", nv * (nu + 1): "bl"}
        pts, names, last = [], [], None
        for k in ring:
            q = np.array(UV[k])
            if k in corners:
                pts.append([1000 * q[0], 1000 * q[1], 0])
                names.append(corners[k])
                last = q
            elif np.linalg.norm(q - last) >= STEP:
                pts.append([1000 * q[0], 1000 * q[1], 2])
                last = q
        signed = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2
        outl[key] = dict(points=pts, corners=names, ccw=bool(signed > 0))
        ext = np.array(UV).max(0) * 1000
        print(f"OUT {key}: {len(V)} vertices, flat {ext[0]:.0f} x {ext[1]:.0f} mm, {len(pts)} outline points", flush=True)
    (D / "outlines.json").write_text(json.dumps(outl))
    (D / "draft.json").write_text(json.dumps(dict(
        CY=CY, angles_deg=[math.degrees(a) for a in (a_fl, a_fr, a_bl, a_br)], channel_front_mm=1000 * Lf,
        channel_back_mm=1000 * Lb, front_hem_mm=1000 * Wb, back_hem_mm=1000 * Lt * FLARE, panel_mm=1000 * H,
        half_skirt_mm=1000 * Hb, y_front=y_front, back_gather=Lt / Lb), indent=1))
    print("OUT wrote", D, flush=True)


# ============================================================================================== MD: drape and measure ===
def drape(opts):
    import mdsew
    from mdsew import md
    O = json.loads((D / "outlines.json").read_text())
    r = md("import utility_api\nutility_api.NewProject()\nresult = 1")
    if r.get("error"):
        raise SystemExit(r["error"])
    r = md(mdsew.md_vars(CLEAN="", AVATAR=(D / "avatar.obj").as_posix(), OBJS=[f"{D.as_posix()}/{n}.obj" for n in ORDER],
                         ORDER=ORDER, MIRRORS=[], NAMES=[NAMES[n] for n in ORDER]) + mdsew.PLACE, 900)
    if r.get("error"):
        raise SystemExit(r["error"])
    pieces = r["result"]["pieces"]
    pairs, fit, report = mdsew.sew_by_position(O, pieces, ORDER, SEAMS)
    shrink = mdsew.shrinkage(fit, ORDER)
    print("shrinkage back to the cut size, % per piece:", dict(zip(ORDER, shrink)))
    for n in ORDER:
        f, sc = fit[n], fit[n]["scale"]
        print(f"{n}: {len(f['lines'])} traced lines; MD's piece {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up; points within {f['worst']:.1f} mm of the draft")
    print("\n".join(report))
    if opts.get("dry") == "1":
        return
    tag = opts.get("tag", "a")
    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/kunoichi-skirt-{tag}.zprj",
                         FABRIC=FABRIC, PAIRS=pairs, LAYER=[0, 0, 0, 0], SHRINK=shrink,
                         FROZEN=[ORDER.index("front_casing"), ORDER.index("back_casing")], PD=float(opts.get("pd", 6)),
                         STEPS=[int(s) for s in opts.get("steps", "100,300,600").split(",")])
    r = md(head + mdsew.SIMULATE, 3000)
    print("MD", r.get("error") or r["result"])


def measure(opts):
    import mdsew
    tag = opts.get("tag", "a")
    frames = [(fr, D / f"drape-{tag}-{fr}.obj") for fr in ["start"] + opts.get("steps", "100,300,600").split(",")]
    print("\n".join(mdsew.measure_lines(mdsew.measure_drape(frames, D / "avatar.obj"), frames, height_offset_cm=.68)))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    cmd = args[0] if args else ""
    opts = dict(a.split("=", 1) for a in args[1:] if "=" in a)
    if cmd == "prep":
        OPT.update(opts)
        prep()
    elif cmd == "drape":
        drape(opts)
    elif cmd == "measure":
        measure(opts)
    else:
        raise SystemExit(__doc__)
