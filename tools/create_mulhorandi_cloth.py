"""Mulhorandi Priestess Outfit, stage 3: the cloth group's pieces on HUM_F (belt, wrap skirt, brief).

What the rough test settled in game (mulhorandi-priestess-test 1.0.0.1-1.0.0.7, the user, 2026-11-30):
- the skirt is test C: the close shape (hangs plumb from the hips, 8 mm off), on a proxy held to z 0.97 and eased to free
  cloth, spring 25; the belt at z 1.085-1.12; see-through at alpha 0.75 on CHAR_BASE_AlphaTest_2S_Dither;
- the brief is the Aerobics leotard's shell cut flat at z 1.042, with cords up over the hip bones ("That looks perfect");
- "some clipping in the usual area (Sock Hop) when kneeling and sneaking": the thighs through the front. The Sock Hop
  answer was a shorter ease in front, where the body passes the skirt's skinned shape, and a longer one behind
  (references/cloth.md §4), so the proxy here eases over EASE_FRONT in front of the thighs and EASE_REAR elsewhere.

Pieces (objects.md): the belt is one ring of linked discs, each a real disc standing off the cloth (the spirals are
surface detail, for the normal map); the skirt is one cloth, its hems in the textures; the brief is one piece.

  blender.cmd --background reference/game/bodies/HUM_F/HUM_F_reference.blend --python-exit-code 1
      --python tools/create_mulhorandi_cloth.py -- [--render <absolute folder>] [--save]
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

OUT = ROOT / "reference/game/workbench/mulhorandi-priestess.blend"
DISC = .035                                                       # a disc's diameter: the belt's height [the test's belt, passed in game]
PLAQUE_H, PLAQUE_RIM, PLAQUE_STEP = .030, .0030, .0008            # the back clasp: height, its raised border and the border's step [mine; the badge is 57 x 23.5 mm]
DISC_OFF, DISC_THICK = .0085, .0030                               # its back off the plumb hull (over the skirt's top at 6 mm) and its thickness [mine]
GIRDLE_STRAP_H, GIRDLE_STRAP_T = .030, .0018                      # the band the discs are riveted to: its height (it covers the skirt's rolled top edge, z 1.1165), and its thickness inward from the discs' backs [mine]
CLASP_AT, CLASP_GAP, TONGUE = .010, .003, (.010, .012)            # where the band opens under the plaque (in from its end), the opening, and the tongue across it (length, height) [mine]
HEM_R = .0015                                                     # the skirt's rolled hem: a tube round its four edges [mine]
HOLD, EASE_FRONT, EASE_REAR = .97, .12, .25                       # the test's hold; 25 cm was the test's ease all round, 12 in front is the Sock Hop skirt's [mine here]


def belt(name):
    """One ring of flat discs linked edge to edge round the hips: each disc a shallow dome with a raised rim and a centre
    boss, DISC wide, laid on the belt line's tangent. Their count comes from the line's length."""
    zc = (TOP + BELT_LOW) / 2
    ang = np.linspace(0, 2 * math.pi, 1441)
    path = np.array([at(RUN, a, zc) for a in ang])
    r = np.hypot(path[:, 0], path[:, 1]) + DISC_OFF
    path[:, 0], path[:, 1] = r * np.cos(ang), r * np.sin(ang)
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    arc = np.r_[0, np.cumsum(seg)]
    count = round(arc[-1] / (DISC * .97))                         # 3% overlap, so neighbours link
    R = arc[-1] / count / .97 / 2
    rings = [(.06, 1.0), (.18, 1.0), (.30, .55), (.62, .45), (.84, .62), (.93, 1.0), (1.0, .80), (1.0, 0)]   # (radius share, height share): boss, dish, rim, wall
    n, V, F, T, rigid = 20, [], [], [], []
    pitch = arc[-1] / count
    s_back = float(np.interp(1.5 * math.pi, ang, arc))            # the centre of the back
    shift = s_back % pitch                                        # the discs slide round so that two of them meet there

    def frame(s0):
        s0 = s0 % arc[-1]
        c = np.array([np.interp(s0, arc, path[:, k]) for k in range(3)])
        a = np.interp(s0, arc, ang)
        j = min(int(np.searchsorted(arc, s0)), len(path) - 1)
        tan = path[min(j + 1, len(path) - 1)] - path[max(j - 1, 0)]
        tan /= np.linalg.norm(tan)
        up = np.array(at(RUN, a, TOP)) - np.array(at(RUN, a, BELT_LOW))      # a disc lies on the hip's slope, not upright
        up /= np.linalg.norm(up)
        out = np.cross(tan, up)
        return c, tan, up, out / np.linalg.norm(out)
    # the clasp: a plaque bent to the back, where those two discs would be, a raised border round a flat field for the badge
    length = 3 * pitch - 2 * R + .0014                            # between its neighbours' edges, 0.7 mm into each as the discs overlap
    us = [0, PLAQUE_RIM / length, (PLAQUE_RIM + PLAQUE_STEP) / length]
    us = us + list(np.linspace(us[-1], 1 - us[-1], 13))[1:-1] + [1 - x for x in us[::-1]]
    vs = [0, PLAQUE_RIM / PLAQUE_H, (PLAQUE_RIM + PLAQUE_STEP) / PLAQUE_H]
    vs = vs + list(np.linspace(vs[-1], 1 - vs[-1], 5))[1:-1] + [1 - x for x in vs[::-1]]
    base, nu, nv = 0, len(us), len(vs)
    for iu, u in enumerate(us):
        c, tan, up, out = frame(s_back + (u - .5) * length)
        for iv, v in enumerate(vs):
            edge = iu < 2 or iu > nu - 3 or iv < 2 or iv > nv - 3
            V.append(c + up * (v - .5) * PLAQUE_H + out * (DISC_THICK if edge else DISC_THICK - PLAQUE_STEP))
            T.append(("plaque", 1 - u, v))                        # read from behind in game: against the path here (the workbench is mirror-handed)
    F += [(iu * nv + iv, (iu + 1) * nv + iv, (iu + 1) * nv + iv + 1, iu * nv + iv + 1) for iu in range(nu - 1) for iv in range(nv - 1)]
    rim = [(iu, 0) for iu in range(nu)] + [(nu - 1, iv) for iv in range(1, nv)] + [(iu, nv - 1) for iu in range(nu - 2, -1, -1)] + [(0, iv) for iv in range(nv - 2, 0, -1)]
    back = len(V)                                                 # its back, closed, on the band, and the wall down to it
    for iu, u in enumerate(us):
        c, tan, up, out = frame(s_back + (u - .5) * length)
        for iv, v in enumerate(vs):
            V.append(c + up * (v - .5) * PLAQUE_H)
            T.append(("bronze", .5, .5))
    F += [(back + iu * nv + iv, back + iu * nv + iv + 1, back + (iu + 1) * nv + iv + 1, back + (iu + 1) * nv + iv) for iu in range(nu - 1) for iv in range(nv - 1)]
    ix = [iu * nv + iv for iu, iv in rim]
    F += [(back + ix[(k + 1) % len(ix)], back + ix[k], ix[k], ix[(k + 1) % len(ix)]) for k in range(len(ix))]
    rigid.append((0, len(V)))
    for i in range(count):
        s0 = shift + pitch * (i + .5)
        if abs((s0 - s_back + arc[-1] / 2) % arc[-1] - arc[-1] / 2) < pitch:
            continue                                              # the plaque's place
        c, tan, up, out = frame(s0)
        base = len(V)
        for rs, hs in rings:
            for k in range(n):
                t = 2 * math.pi * k / n
                V.append(c + R * rs * (math.cos(t) * tan + math.sin(t) * up) + out * DISC_THICK * hs)
                T.append(("disc", .5 + .5 * rs * math.cos(t), .5 + .5 * rs * math.sin(t)))
        m = len(rings)
        F += [(base + q * n + k, base + q * n + (k + 1) % n, base + (q + 1) * n + (k + 1) % n, base + (q + 1) * n + k) for q in range(m - 1) for k in range(n)]
        T.append(("disc", .5, .5))
        V.append(c + out * DISC_THICK)                           # the boss's middle: one vertex and a fan (a ring of radius 0 gave zero-area faces, and Divine's GR2 would not read back)
        F += [(len(V) - 1, base + (k + 1) % n, base + k) for k in range(n)]
        T.append(("disc", .5, .5))                               # the disc's back, closed: it sits on the band (the garment review, 2026-12-06: open backs)
        V.append(c)
        last = base + (m - 1) * n
        F += [(len(V) - 1, last + k, last + (k + 1) % n) for k in range(n)]
        rigid.append((base, len(V)))
    # The band the discs and the plaque are riveted to (the garment review, 2026-12-06: the discs only touched, nothing
    # joined them, and nothing held the skirt): a bronze strip under their backs, GIRDLE_STRAP_H tall, lying on the skirt's
    # top edge and pressing it to the hips. It opens under the plaque, CLASP_AT in from the plaque's end: the plaque is
    # riveted to one end, and a tongue on it slides into the other end's slot, so the girdle comes off over the hips.
    s_gap = s_back + length / 2 - CLASP_AT
    span = arc[-1] - CLASP_GAP
    ks = max(int(span / .006), 8)
    ring0 = len(V)
    for i in range(ks + 1):
        c, tan, up, out = frame(s_gap + CLASP_GAP / 2 + span * i / ks)
        for dz, dd in ((.5, 0), (-.5, 0), (-.5, -GIRDLE_STRAP_T), (.5, -GIRDLE_STRAP_T)):
            V.append(c + up * dz * GIRDLE_STRAP_H + out * dd)
            T.append(("bronze", .5, .5))
    F += [(ring0 + i * 4 + k, ring0 + (i + 1) * 4 + k, ring0 + (i + 1) * 4 + (k + 1) % 4, ring0 + i * 4 + (k + 1) % 4) for i in range(ks) for k in range(4)]
    F += [(ring0 + 3, ring0 + 2, ring0 + 1, ring0), (ring0 + ks * 4, ring0 + ks * 4 + 1, ring0 + ks * 4 + 2, ring0 + ks * 4 + 3)]     # its two ends at the opening
    c, tan, up, out = frame(s_gap)
    tb = len(V)
    for sx in (-1, 1):
        for sz in (-1, 1):
            for dd in (-.0003, -GIRDLE_STRAP_T + .0003):
                V.append(c + tan * sx * TONGUE[0] / 2 + up * sz * TONGUE[1] / 2 + out * dd)
                T.append(("bronze", .5, .5))
    F += [(tb, tb + 1, tb + 3, tb + 2), (tb + 4, tb + 6, tb + 7, tb + 5), (tb, tb + 4, tb + 5, tb + 1), (tb + 2, tb + 3, tb + 7, tb + 6), (tb, tb + 2, tb + 6, tb + 4), (tb + 1, tb + 5, tb + 7, tb + 3)]
    o = mesh(name, V, F)
    set_uv(o, T)
    N = near(co(o))
    thigh = np.array([g.startswith(("Hip_", "Knee_")) for g in GROUPS])
    N[:, GI["Root_M"]] += N[:, thigh].sum(1)
    N[:, thigh] = 0
    for lo, hi in rigid:                                          # a disc and the plaque are rigid: every vertex takes the piece's mean weights
        N[lo:hi] = N[lo:hi].mean(0)
    weight(o, N)
    o["part"] = "belt"
    print(f"OUT {name}: plaque {1000 * length:.1f} x {1000 * PLAQUE_H:.0f} mm at the back centre, slid {1000 * shift:.1f} mm; {count - 2} discs of {2000 * R:.1f} mm on a line {1000 * arc[-1]:.0f} mm long, {len(V)} v; front {DISC_OFF * 1000 + DISC_THICK * 1000:.1f} mm off the hull")
    return o


# --- the bandeau ------------------------------------------------------------------------------------------------------
APEX = (.086, .157, 1.392)                                        # the nipple's tip [measured: the body's farthest point out of the taut outline]; the breast's foremost point is (.065, .159, 1.369), the fold under it z 1.325, its top 1.43
BAND_LOW = 1.345                                                  # the lower edge: 47 mm under the nipple and 20 mm above the fold, so that much of the underside shows [mine; the user: "the bottom of the breast slightly exposed ... No nipple"]
BAND_TOP, BAND_TOP_SIDE = 1.430, 1.400                            # the top edge over the breasts, and under the arms and behind (the armpit is at 1.425) [mine]
BAND_GAP = .022                                                   # half the gap between the panels, bridged by the clasp [source: about 4 cm]
NIPPLE = .0015                                                    # the panel's inside clears the nipple's tip by this [mine]
BAND_OFF, BAND_THICK = .0035, .0020                               # the suede outside the taut hull, and its thickness [mine]


def chest_section(z):
    """The torso outline at height z as radii at ANG, by rays from the axis outward (so the arms are not hit); a ray that
    runs into an arm is dropped."""
    r = np.zeros(NA)
    for i, t in enumerate(ANG):
        h = BT.ray_cast(Vector((0, 0, z)), Vector((math.cos(t), math.sin(t), 0)), .5)[0]
        r[i] = math.hypot(h.x, h.y) if h and math.hypot(h.x, h.y) < .19 else 0
    return r


PLATE_W, PLATE_H, PLATE_R = .105, .085, .085                     # a plate's width along its arc, its height, and the arc's radius [source: about 10 x 8.5 cm; radius mine]
PLATE_X, PLATE_YAW, PLATE_TILT = .074, math.radians(18), math.radians(20)   # its middle, how far it faces outward, how far it leans back at the top [mine]
PLATE_THICK, PLATE_CLEAR = .003, .0010                            # the plate's thickness and its inside off the skin's nearest point [mine]
LINK_L = .011                                                     # a band link's length: the centre bar's links are about that [measured]
STRAP_H, STRAP_THICK, STRAP_CLEAR = .009, .002, .0012              # the metal band round the back, and its inside off the chest outline at the nearest [mine]


def bandeau(name):
    """The top (the user, 2026-11-30: "rigid arced plates against the breast connected with a metallic band in the center
    and around the back"). Each plate is a rectangle cut from a cylinder: curved one way only, PLATE_R round, leaning back
    PLATE_TILT, facing PLATE_YAW outward, pushed off the breast until its inside clears the skin's nearest point by
    PLATE_CLEAR. It does not follow the breast. A bar of five links joins the plates' inner edges; a flat metal band runs
    from their outer edges round the back, taut on the chest's convex outline. One piece, every part rigid on the chest."""
    zs = np.linspace(BAND_TOP + .02, BAND_LOW - .02, 22)
    H = np.array([hull_radii(chest_section(z)) for z in zs])

    def r_at(a, z):
        i = np.interp(z, zs[::-1], np.arange(len(zs))[::-1])
        k = (a % (2 * math.pi)) / (2 * math.pi) * NA
        i0, k0 = min(int(i), len(zs) - 2), int(k) % NA
        fi, fk = i - i0, k - int(k)
        return ((1 - fi) * ((1 - fk) * H[i0, k0] + fk * H[i0, (k0 + 1) % NA]) + fi * ((1 - fk) * H[i0 + 1, k0] + fk * H[i0 + 1, (k0 + 1) % NA]))
    zc = (BAND_LOW + BAND_TOP) / 2
    V, F, frames, T = [], [], {}, []
    cols, rows = 16, 10
    sel = (BV[:, 2] > 1.28) & (BV[:, 2] < 1.48) & (BV[:, 1] > .03) & (np.abs(BV[:, 0]) < .17)
    Q = BV[sel]
    def seat(sx, yaw, tilt):
        """A plate facing `yaw` outward and leaning `tilt` back, pushed off the breast until its inside clears the nearest
        skin by PLATE_CLEAR; also how far its inside then stands in front of the nipple's tip."""
        n0 = np.array((sx * math.sin(yaw), math.cos(yaw), 0))
        u = np.array((math.cos(yaw), -sx * math.sin(yaw), 0))
        up = np.array((0, 0, 1.0))
        v = math.cos(tilt) * up - math.sin(tilt) * n0
        n = math.cos(tilt) * n0 + math.sin(tilt) * up
        c = np.array((sx * PLATE_X, .150, zc))
        rel = Q - c
        t, a_, b_ = rel @ v, rel @ u, rel @ n
        s_ = PLATE_R * np.arcsin(np.clip(a_ / PLATE_R, -1, 1))
        inside = (np.abs(t) < PLATE_H / 2 + .004) & (np.abs(s_) < PLATE_W / 2 + .004)
        need = (b_ - PLATE_R * (np.cos(s_ / PLATE_R) - 1))[inside]
        c = c + n * (need.max() + PLATE_CLEAR + PLATE_THICK)
        tip = np.array((sx * APEX[0], APEX[1], APEX[2])) - c
        st = PLATE_R * math.asin(max(-1, min(1, (tip @ u) / PLATE_R)))
        gap = PLATE_R * (math.cos(st / PLATE_R) - 1) - PLATE_THICK - tip @ n
        return c, u, v, n, need, gap
    # The plate sits as close over the nipple as a rigid plate can (the user, 1.0.0.4 in game: "if you look carefully you can
    # see the nipples ... bring the plates a tiny bit closer"): of the ways it can face and lean, the one whose inside is
    # nearest the nipple's tip. No mask hides a nipple: it is the body's own skin, and `Nipple Covers` is already masked.
    first = seat(1, PLATE_YAW, PLATE_TILT)[5]
    BEST = min(((math.radians(y), math.radians(t_)) for y in range(12, 21, 2) for t_ in range(20, 29, 2)), key=lambda a: seat(1, *a)[5])     # within a few degrees of the look the user approved (18/20): at 6/40, the free optimum, the plates lay back like awnings
    print(f"OUT plates: facing {math.degrees(BEST[0]):.0f} deg out, leaning {math.degrees(BEST[1]):.0f} back; inside {1000 * seat(1, *BEST)[5]:.1f} mm in front of the nipple (was {1000 * first:.1f} at {math.degrees(PLATE_YAW):.0f}/{math.degrees(PLATE_TILT):.0f})")
    for sx in (1, -1):
        c, u, v, n, need, gap = seat(sx, *BEST)
        frames[sx] = (c, u, v, n)

        def pt(s1, t1, depth, c=c, u=u, v=v, n=n):
            nor = u * math.sin(s1 / PLATE_R) + n * math.cos(s1 / PLATE_R)
            return c + u * PLATE_R * math.sin(s1 / PLATE_R) + n * PLATE_R * (math.cos(s1 / PLATE_R) - 1) + v * t1 - nor * depth
        base = len(V)
        g = (cols + 1) * (rows + 1)
        for depth in (0, PLATE_THICK):
            for i in range(cols + 1):
                for k in range(rows + 1):
                    V.append(pt(-PLATE_W / 2 + PLATE_W * i / cols, PLATE_H / 2 - PLATE_H * k / rows, depth))
                    T.append(("plate", i / cols if sx > 0 else 1 - i / cols, 1 - k / rows))   # u 0 at the inner edge on both, so the chevrons point to the middle
        q = rows + 1
        F += [(base + i * q + k, base + (i + 1) * q + k, base + (i + 1) * q + k + 1, base + i * q + k + 1) for i in range(cols) for k in range(rows)]
        F += [(base + g + i * q + k, base + g + i * q + k + 1, base + g + (i + 1) * q + k + 1, base + g + (i + 1) * q + k) for i in range(cols) for k in range(rows)]
        F += [(base + i * q + e, base + g + i * q + e, base + g + (i + 1) * q + e, base + (i + 1) * q + e) for i in range(cols) for e in (0, rows)]
        F += [(base + i * q + k, base + i * q + k + 1, base + g + i * q + k + 1, base + g + i * q + k) for i in (0, cols) for k in range(rows)]
        frames[sx] = (c, u, v, n, pt)
        clear = need.max()
        top_gap = min(np.linalg.norm(Q - pt(s1, PLATE_H / 2, PLATE_THICK), axis=1).min() for s1 in np.linspace(-PLATE_W / 2, PLATE_W / 2, 9))
        print(f"OUT plate {'left' if sx > 0 else 'right'}: middle {np.round(c, 3)}, pushed {1000 * clear:.1f} mm out to the breast; its top edge is {1000 * top_gap:.0f} mm from the skin at the nearest")
    # (A soft teal backing over each nipple was tried in 1.0.0.5; the user: "Remove the teal pad, that doesn't look good.
    # The closer plates fixes the issue.")
    plates = len(V)
    # the bar between the plates' inner edges, 40% up, five links
    t_bar = (.40 - .5) * PLATE_H
    ends = [frames[sx][4](-sx * (PLATE_W / 2 - .007), t_bar, PLATE_THICK + .0022) for sx in (1, -1)]   # 7 mm in behind each plate: the bar runs under the plates, its face against their backs (the user, 1.0.0.6: on top it looked odd)
    d = ends[0] - ends[1]
    L = np.linalg.norm(d)
    d /= L
    upb = np.array((0, 0, 1.0))
    lean_b = frames[1][2] + frames[-1][2]                         # the bar leans back as the plates it joins do (the user, 1.0.0.5: "it needs to rotate clockwise a tiny bit"); it stood upright
    lean_b /= np.linalg.norm(lean_b)
    outb = np.cross(d, lean_b)
    outb = outb / np.linalg.norm(outb) * (1 if outb[1] > 0 else -1)
    lean_b = np.cross(outb, d) * (1 if np.cross(outb, d)[2] > 0 else -1)
    links = 5
    for i in range(links):
        x0, x1 = L * i / links + .0006, L * (i + 1) / links - .0006
        base = len(V)
        for x in (x0, x1):
            for z in (-.0045, .0045):
                for y in (-.0015, .0020):
                    V.append(ends[1] + d * x + lean_b * z + outb * y)
                    T.append(("link", float(x == x1), float(z > 0)))
        F += [(base, base + 1, base + 3, base + 2), (base + 4, base + 6, base + 7, base + 5), (base, base + 4, base + 5, base + 1),
              (base + 2, base + 3, base + 7, base + 6), (base, base + 2, base + 6, base + 4), (base + 1, base + 5, base + 7, base + 3)]
    # the band round the back, from each plate's outer edge, taut on the chest's outline
    e_l, e_r = frames[1][4](PLATE_W / 2 - .004, 0, PLATE_THICK / 2), frames[-1][4](-PLATE_W / 2 + .004, 0, PLATE_THICK / 2)
    # The band is tight on the chest, or the top would fall off (the user, 2026-11-30: "it would be tight"; an arc of its own
    # stood 4-18 mm off the ribs). A tight band lies on the taut outline of what it goes round: the convex outline of the
    # torso's own vertices within the band's height, STRAP_CLEAR off it. It touches the ribs and the back's muscles and
    # crosses only the spine's furrow and the hollow under each arm.
    zb = (e_l[2] + e_r[2]) / 2
    arm = np.array([g_.startswith(("Shoulder", "Elbow", "Wrist")) for g_ in GROUPS])
    slab = (np.abs(BV[:, 2] - zb) < STRAP_H / 2 + .004) & (np.abs(BV[:, 0]) < .19) & (BW[:, arm].sum(1) < .5)
    rv = np.hypot(BV[slab, 0], BV[slab, 1])
    kv = np.round((np.arctan2(BV[slab, 1], BV[slab, 0]) % (2 * math.pi)) / (2 * math.pi) * NA).astype(int) % NA
    rmax = np.array([r_at(t, zb) for t in ANG])
    np.maximum.at(rmax, kv, rv)
    tight = hull_radii(rmax)
    yc = 0.0

    def oval(phi):
        return float(np.interp(phi % (2 * math.pi), np.r_[ANG, 2 * math.pi], np.r_[tight, tight[0]])) + STRAP_CLEAR + STRAP_THICK
    a_l, a_r = math.atan2(e_l[1], e_l[0]), math.atan2(e_r[1], e_r[0]) - 2 * math.pi
    m = 120
    path = []
    for i in range(m + 1):
        f = i / m
        phi = a_l + (a_r - a_l) * f
        r = oval(phi)
        path.append((r * math.cos(phi), r * math.sin(phi), e_l[2] + (e_r[2] - e_l[2]) * f))
    # Each end leaves its plate along the plate's own curve and bends onto the chest (the user, 1.0.0.1 in game: "where
    # they meet the angle is wrong"): a cubic from the plate's edge, heading the way the plate's surface runs there, to the
    # tight line a tenth of the way round, heading the way that line runs.
    path = np.array(path)
    K = m // 10
    for sx, edge, s_edge, sl in ((1, e_l, PLATE_W / 2 - .004, slice(0, K + 1)), (-1, e_r, -PLATE_W / 2 + .004, slice(m, m - K - 1, -1))):
        _, u_, _, n_, _ = frames[sx]
        t0 = (u_ * math.cos(s_edge / PLATE_R) - n_ * math.sin(s_edge / PLATE_R)) * sx          # along the plate, outward
        idx = np.arange(m + 1)[sl]
        far = path[idx[-1]]
        t1 = path[idx[-1]] - path[idx[-2]]
        t1 /= np.linalg.norm(t1)
        chord = np.linalg.norm(far - edge)
        for j, i in enumerate(idx):
            q = j / K
            h00, h10, h01, h11 = 2 * q ** 3 - 3 * q ** 2 + 1, q ** 3 - 2 * q ** 2 + q, -2 * q ** 3 + 3 * q ** 2, q ** 3 - q ** 2
            path[i] = h00 * edge + h10 * chord * t0 + h01 * far + h11 * chord * t1
    print(f"OUT back band: tight on the torso's taut outline at z {zb:.3f}, {1000 * STRAP_CLEAR:.1f} mm off it; {int(slab.sum())} body vertices in its height")
    for _ in range(3):                                            # the outline is sampled; lift any point whose inside still meets the skin
        for i, q_ in enumerate(path):
            rad = np.array((q_[0], q_[1], 0)) / math.hypot(q_[0], q_[1])
            near_skin = min(to_skin(q_ - rad * STRAP_THICK + np.array((0, 0, dz))) for dz in (-STRAP_H / 2, 0, STRAP_H / 2))
            if near_skin < STRAP_CLEAR:
                path[i] = q_ + rad * (STRAP_CLEAR - near_skin)
    # The band is a chain of the same links as the bar between the plates (the user, 1.0.0.5: "the same notched metal look
    # of the center connector"): boxes LINK_L long along the band's line, each turned to the line and, near a plate, to the
    # plate's lean.
    seg = np.linalg.norm(np.diff(path, axis=0), axis=1)
    arc = np.r_[0, np.cumsum(seg)]
    count = max(int(round(arc[-1] / LINK_L)), 1)
    pitch = arc[-1] / count

    def on_path(s_):
        return np.array([np.interp(s_, arc, path[:, k_]) for k_ in range(3)])
    # The band closes at the back centre with a box clasp two links long, a little taller and thicker than the links,
    # in two halves (the garment review, 2026-12-06: the plates and a closed chain had no way on or off; objects.md row 4
    # asked for a clasp there).
    jc = (count - 2) // 2
    for j in range(count):
        if j == jc + 1:
            continue
        clasp = j == jc
        p0, p1 = on_path(j * pitch + .0006), on_path((j + (2 if clasp else 1)) * pitch - .0006)
        tan = (p1 - p0) / np.linalg.norm(p1 - p0)
        i_mid = np.interp((j + (1 if clasp else .5)) * pitch, arc, np.arange(m + 1))
        e = min(i_mid, m - i_mid) / K                             # 0 at a plate, 1 where the band is on the chest
        lean = frames[1 if i_mid < m / 2 else -1][2]
        w_ = 1 if e >= 1 else 3 * e * e - 2 * e ** 3
        up_i = lean + (upb - lean) * w_
        nor = np.cross(up_i, tan)
        nor /= np.linalg.norm(nor)
        mid_ = (p0 + p1) / 2
        nor = nor if nor @ np.array((mid_[0], mid_[1], 0)) > 0 else -nor
        up_i = np.cross(tan, nor)
        up_i = up_i if up_i[2] > 0 else -up_i
        pm = (p0 + p1) / 2
        zh, yo = (.0060, .0020) if clasp else (.0045, .0012)
        for a_, b_ in (((p0, pm - tan * .0004), (pm + tan * .0004, p1)) if clasp else ((p0, p1),)):
            base = len(V)
            for q_, x_end in ((a_, 0.0), (b_, 1.0)):
                for z in (-zh, zh):
                    for y in (-STRAP_THICK, yo):
                        V.append(q_ + up_i * z + nor * y)
                        T.append(("link", x_end, float(z > 0)))
            F += [(base, base + 1, base + 3, base + 2), (base + 4, base + 6, base + 7, base + 5), (base, base + 4, base + 5, base + 1),
                  (base + 2, base + 3, base + 7, base + 6), (base, base + 2, base + 6, base + 4), (base + 1, base + 5, base + 7, base + 3)]
    print(f"OUT back band: a box clasp at the back centre, {1000 * (2 * pitch - .0012):.1f} mm long, 12 mm tall")
    print(f"OUT back band: {count} links of {1000 * pitch:.1f} mm; the bar between the plates has {links} of {1000 * L / links:.1f} mm")
    o = mesh(name, V, F)
    set_uv(o, T)
    P = co(o)
    tor = (BV[:, 2] > 1.25) & (BV[:, 2] < 1.52) & (np.abs(BV[:, 0]) < .17)
    Qt, Wq = BV[tor], BW[tor].copy()
    arm = np.array([g_.startswith(("Shoulder", "Elbow", "Wrist")) for g_ in GROUPS])
    Wq[:, arm] = 0
    Wq /= np.maximum(Wq.sum(1, keepdims=True), 1e-9)
    W = np.zeros((len(P), len(GROUPS)))
    for i, q_ in enumerate(P):
        dd = np.linalg.norm(Qt - q_, axis=1)
        g_ = np.exp(-((dd - dd.min()) / .025) ** 2 / 2)
        W[i] = g_ @ Wq / g_.sum()
    W[:] = W.mean(0)                                              # metal: the whole top is one rigid thing on the chest
    weight(o, W)
    for p_ in o.data.polygons:
        p_.use_smooth = max(p_.vertices) < plates
    o["part"] = "bandeau"
    o["clasp_from"] = plates
    deep = np.array([to_skin(q_) for q_ in P])
    used = {GROUPS[j]: round(float(W[0, j]), 2) for j in np.flatnonzero(W[0] > .02)}
    low = min(P[:plates, 2])
    print(f"OUT {name}: {len(P)} v; plates z {low:.3f}..{P[:plates, 2].max():.3f}; to skin {1000 * deep.min():.1f} mm at the nearest, under 0: {int((deep < 0).sum())}; "
          f"lower edge {1000 * (low - 1.325):.0f} mm above the fold, {1000 * (APEX[2] - low):.0f} mm under the nipple; weights {used}")
    return o



BELT = belt("MP_Belt")
BANDEAU = bandeau("MP_Bandeau")
BRIEF = brief("MP_Brief")
def hem(sheet, rows):
    """A rolled hem round the wrap's four edges (the garment review, 2026-12-06: one sheet with raw edges): a tube HEM_R
    round each edge, the sheet running into it. The linen itself stays one layer: it is a sheer weave, and a second layer
    would hide what the see-through band shows. The tube takes the sheet's UVs at its edge, so the painted hem lies on it."""
    n, R = COLUMNS + 1, rows + 1
    G = co(sheet).reshape(R, n, 3)
    idx = [(0, k) for k in range(n)] + [(i, n - 1) for i in range(1, R)] + [(R - 1, k) for k in range(n - 2, -1, -1)] + [(i, 0) for i in range(R - 2, 0, -1)]
    pts = np.array([G[i, k] for i, k in idx])
    L, sides = len(pts), 6
    V, UV = [], []
    for j, (i, k) in enumerate(idx):
        t = pts[(j + 1) % L] - pts[j - 1]
        t /= np.linalg.norm(t)
        nn = np.cross(G[i, min(k + 1, n - 1)] - G[i, max(k - 1, 0)], G[min(i + 1, R - 1), k] - G[max(i - 1, 0), k])
        nn -= t * (nn @ t)
        nn /= np.linalg.norm(nn)
        b = np.cross(t, nn)
        for q in range(sides):
            f = 2 * math.pi * q / sides
            V.append(pts[j] + HEM_R * (math.cos(f) * nn + math.sin(f) * b))
            UV.append((.02 + .96 * k / COLUMNS, SKIRT_V0 + (.98 - SKIRT_V0) * (G[i, k][2] - LOW) / (TOP - LOW)))
    F = [(j * sides + q, ((j + 1) % L) * sides + q, ((j + 1) % L) * sides + (q + 1) % sides, j * sides + (q + 1) % sides) for j in range(L) for q in range(sides)]
    tube = mesh(sheet.name + "_Hem", V, F)
    uv = tube.data.uv_layers.new(name="UVMap")
    for li, loop in enumerate(tube.data.loops):
        uv.data[li].uv = UV[loop.vertex_index]
    for ob in bpy.context.view_layer.objects:
        ob.select_set(ob in (sheet, tube))
    bpy.context.view_layer.objects.active = sheet
    bpy.ops.object.join()
    print(f"OUT {sheet.name}: rolled hem, {L} rings of {sides} round its edges, {2000 * HEM_R:.0f} mm across")


def skirt_grade(P):
    a = np.degrees(np.arctan2(P[:, 1], P[:, 0])) % 360
    front = ss(170, 150, a) * ss(20, 40, a)                       # 1 over the fronts of both thighs, 0 behind and at her sides
    ease = EASE_REAR + (EASE_FRONT - EASE_REAR) * front
    return np.clip((HOLD - P[:, 2]) / ease, 0, 1), front


SKIRT, _, _ = wrap("MP_Skirt", CLOSE, even_grid(48))
hem(SKIRT, 48)
hang(SKIRT, 1.0)
P = co(SKIRT)
grade, front = skirt_grade(P)
paint(SKIRT, grade >= .25)
PROXY, _, _ = wrap("MP_Skirt_Proxy", CLOSE, even_grid(48))       # the simulated sheet: the wrap without its hem
hang(PROXY, 1.0)
paint(PROXY, skirt_grade(co(PROXY))[0], physics=True)
for o in (BELT, BRIEF, SKIRT):
    o.data.calc_loop_triangles()
    Q = co(o)
    print(f"OUT {o.name}: {len(Q)} v, {len(o.data.loop_triangles)} t, z {Q[:, 2].min():.3f}..{Q[:, 2].max():.3f}")
deep = np.array([to_skin(q) for q in co(BELT)])
print(f"OUT belt to skin: {1000 * deep.min():.1f}..{1000 * deep.max():.1f} mm (median {1000 * np.median(deep):.1f}), under 0: {int((deep < 0).sum())}")
zf = P[(grade >= 1) & (front > .9), 2].max()
zr = P[(grade >= 1) & (front < .1), 2].max()
print(f"OUT skirt: held above z {HOLD}, wholly free below {zf:.3f} in front of the thighs and {zr:.3f} elsewhere")

if "--poses" in ARGS:
    import mulhorandi_cloth_poses
    mulhorandi_cloth_poses.check(SKIRT, grade, BRIEF)

if "--poses-fine" in ARGS:
    import mulhorandi_cloth_poses
    fine = (("run", "LOCO_Run_F_Peace_01", 24), ("sprint", "LOCO_Sprint_F_Combat_01", 16))
    for lim in (.25,):                                       # the part of the visible skirt that is skinned only; then the whole skirt as if skinned
        print("OUT -- limit", lim)
        mulhorandi_cloth_poses.check(SKIRT, grade, BRIEF, limit=lim, moves=fine)

if "--hands" in ARGS:
    import mulhorandi_cloth_poses
    mulhorandi_cloth_poses.hands(SKIRT)

if "--save" in ARGS:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT), copy=True)
    print("OUT saved", OUT)

if "--shot" in ARGS:                                               # pose the rig for the pictures: --shot <animation stem> <share of its length>
    import anim_poses as ap
    from mulhorandi_lib import _skel
    an = ap.Animation(ROOT / f"reference/game/anims/HUM_F_Rig_DFLT_{ARGS[ARGS.index('--shot') + 1]}.dae")
    ap.apply(rig, ap.world_deltas(_skel, an, an.length * float(ARGS[ARGS.index('--shot') + 2])))
    bpy.context.view_layer.update()

if RENDER:
    RENDER.mkdir(parents=True, exist_ok=True)
    for o, c in ((body, (.72, .5, .4)), (BELT, (.62, .45, .20)), (SKIRT, (.80, .70, .40)), (BRIEF, (.05, .42, .42)), (BANDEAU, (.05, .42, .42))):
        o.data.materials.clear()
        m = bpy.data.materials.new(o.name)
        m.diffuse_color = (*c, 1)
        o.data.materials.append(m)
        for p in o.data.polygons:
            p.material_index = 0
    PROXY.hide_render = True
    gold = bpy.data.materials.new("gold")
    gold.diffuse_color = (.75, .58, .22, 1)
    BANDEAU.data.materials.append(gold)
    for p in BANDEAU.data.polygons:
        p.material_index = 1 if min(p.vertices) >= BANDEAU["clasp_from"] else 0
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_cavity, sh.show_backface_culling = "STUDIO", "MATERIAL", True, False
    scene.view_settings.view_transform = "Standard"
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.data.type = "ORTHO"

    def shoot(tag, d, target, scale, size):
        scene.render.resolution_x, scene.render.resolution_y = size
        cam.data.ortho_scale = scale
        d = Vector(d).normalized()
        cam.location = Vector(target) + d * 4
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = str(RENDER / (tag + ".png"))
        bpy.ops.render.render(write_still=True)
    for o in scene.objects:
        o.hide_render = o not in (body, BELT, SKIRT, BRIEF, BANDEAU)
    for v, d in dict(front=(0, 1, 0), left=(1, 0, 0), back=(0, -1, 0), right=(-1, 0, 0)).items():
        shoot("cloth_" + v, d, (0, 0, .76), 1.0, (520, 760))
    shoot("cloth_belt_front", (0, 1, .1), (0, 0, 1.09), .30, (900, 420))
    shoot("cloth_belt_side", (1, .6, .15), (0, 0, 1.09), .30, (900, 420))
    shoot("cloth_belt_back_close", (0, -1, .1), (0, -.11, 1.10), .20, (900, 520))
    shoot("skirt_opening", (1, .3, 0), (.16, .05, .80), .50, (520, 760))
    shoot("skirt_hem_close", (.3, 1, -.25), (.05, .10, .47), .22, (620, 520))
    SKIRT.hide_render = True
    shoot("cloth_noskirt_front", (0, 1, 0), (0, 0, 1.03), .50, (620, 520))
    shoot("cloth_noskirt_back", (0, -1, 0), (0, 0, 1.03), .50, (620, 520))
    for v, d in dict(front=(0, 1, 0), q=(.7, .7, .1), left=(1, 0, 0), back=(0, -1, 0), below=(.15, 1, -.75), above=(0, 1, .8)).items():
        shoot("bandeau_" + v, d, (0, .03, 1.385), .46, (620, 520))
    shoot("bandeau_clasp_back", (0, -1, .1), (0, -.09, 1.388), .14, (620, 520))
    shoot("bandeau_bar_close", (0, 1, .05), (0, .15, 1.39), .09, (620, 520))          # the links between the plates
    shoot("bandeau_band_close", (.6, -1, .1), (.08, -.08, 1.39), .09, (620, 520))     # the back band's links, behind her left side
    shoot("bandeau_band_edge", (.3, -.4, 1), (.10, -.088, 1.388), .04, (620, 520))
