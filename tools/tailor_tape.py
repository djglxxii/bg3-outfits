"""A tape measure for the blind tailor (docs/pattern-from-description.md): a stdio MCP server that measures the
client's figure and does nothing else. Usage: python tailor_tape.py <figure.npz> (from tools/make_tailor_figure.py).
All answers in cm: heights above the floor, x from the centre line toward the client's left, y forward (+) or back (-)
of a plumb line through the ankle. Girths are tape girths (the tape bridges hollows)."""
import json, sys
import numpy as np

D = np.load(sys.argv[1]); V = D["V"].astype(float); E = D["E"]; ARM = D["arm"]; JT = json.loads(str(D["joints"]))
TORSO = ARM < 0.5
TOP = float(V[:, 2].max())


def hull(P):
    P = np.unique(np.round(np.asarray(P, float), 5), axis=0); P = P[np.lexsort((P[:, 1], P[:, 0]))]
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def half(pts):
        out = []
        for p in pts:
            while len(out) >= 2 and cr(out[-2], out[-1], p) <= 0: out.pop()
            out.append(p)
        return out
    return np.array(half(P)[:-1] + half(P[::-1])[:-1])


def cut(mask, o, n):
    Em = E[mask[E[:, 0]] & mask[E[:, 1]]]; n = np.asarray(n, float); n /= np.linalg.norm(n)
    a, b = V[Em[:, 0]], V[Em[:, 1]]; da, db = (a - o) @ n, (b - o) @ n
    m = da * db < 0; t = da[m] / (da[m] - db[m]); return a[m] + (b[m] - a[m]) * t[:, None]


def level(h, mask=TORSO):
    P = cut(mask, np.array([0, 0, h]), [0, 0, 1])
    return hull(P[:, :2]) if len(P) >= 6 else None


per = lambda H: float(np.sum(np.linalg.norm(H - np.roll(H, -1, 0), axis=1)))
CROTCH = float(V[(np.abs(V[:, 0]) < 0.6) & TORSO][:, 2].min())


def split(H, y0):
    f = b = 0.0
    for p, q in zip(H, np.roll(H, -1, 0)):
        L = float(np.linalg.norm(q - p))
        if (p[1] - y0) * (q[1] - y0) < 0:
            t = (y0 - p[1]) / (q[1] - p[1]); a = L * t
            f, b = (f + a, b + L - a) if p[1] > y0 else (f + L - a, b + a)
        elif min(p[1], q[1]) >= y0: f += L
        else: b += L
    return f, b


def girth_at(h, split_y=None, part="body"):
    h = float(h)
    if part == "leg":
        if h > CROTCH: return f"a single leg is measured below the crotch ({CROTCH:.1f})"
        H = level(h, TORSO & (V[:, 0] > 0))
    else:
        H = level(h)
    if H is None: return f"nothing to measure at height {h}"
    s = f"height {h:.1f}: girth {per(H):.1f}; width {np.ptp(H[:, 0]):.1f}; depth {np.ptp(H[:, 1]):.1f}; front at y {H[:, 1].max():+.1f}; back at y {H[:, 1].min():+.1f}"
    s += f"; outer side at x {H[:, 0].max():.1f}" + (f"; inner side at x {H[:, 0].min():.1f}" if part == "leg" else "")
    if part != "leg" and h < CROTCH: s += " (both legs together, the tape bridging the gap)"
    if split_y is not None:
        f, b = split(H, float(split_y)); s += f"; in front of y {float(split_y):+.1f}: {f:.1f}, behind it: {b:.1f}"
    return s


def girths(top, bottom, step=2.0, part="body", split_y=None):
    top, bottom, step = float(top), float(bottom), max(0.5, abs(float(step)))
    hs = np.arange(max(top, bottom), min(top, bottom) - 1e-6, -step)
    if len(hs) > 60: return "too many levels: at most 60 a call"
    return "\n".join(girth_at(h, split_y, part) for h in hs)


def line_xy(h, line):
    if line in ("centre_front", "centre_back"):
        P = cut(TORSO, np.array([0, 0, h]), [0, 0, 1]); P = P[np.abs(P[:, 0]) < 1.0]
        if not len(P): return None
        return P[:, 1].max() if line == "centre_front" else P[:, 1].min()
    H = level(h)
    if H is None: return None
    return {"front": H[:, 1].max(), "back": H[:, 1].min(), "side": H[:, 0].max()}[line]


def over_body(line, top, bottom):
    if line not in ("front", "back", "side", "centre_front", "centre_back"):
        return "line must be front (the most forward point at each height), back, side, centre_front or centre_back"
    top, bottom = max(float(top), float(bottom)), min(float(top), float(bottom))
    hs = np.arange(top, bottom - 1e-6, -0.5); sign = -1 if "back" in line else 1
    pts = [(sign * v, h) for h in hs if (v := line_xy(h, line)) is not None]
    if len(pts) < 2: return "nothing to measure there"
    pts = np.array(pts); a, b = pts[0], pts[-1]; H = hull(pts)
    ch = np.array(sorted([q for q in H if q[0] >= np.interp(q[1], [b[1], a[1]], [b[0], a[0]]) - 1e-9], key=lambda q: -q[1]))
    tape = float(np.sum(np.linalg.norm(np.diff(ch, axis=0), axis=1)))
    skin = float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))
    return (f"{line}, height {top:.1f} down to {bottom:.1f}: tape held taut over the body {tape:.1f}; following the surface into "
            f"every hollow {skin:.1f}; straight down {top - bottom:.1f}. The line stands at {sign * a[0]:+.1f} at the top and {sign * b[0]:+.1f} at the bottom"
            + (" (x from centre)" if line == "side" else " (y from the plumb line)"))


def shoulder_line(start=4.0, end=22.0, step=1.0):
    out = []
    for x in np.arange(float(start), float(end) + 1e-6, max(0.5, float(step)))[:40]:
        P = cut(np.ones(len(V), bool), np.array([x, 0, 0]), [1, 0, 0]); P = P[P[:, 2] > JT["Shoulder_L"][2] - 9]
        if len(P):
            q = P[P[:, 2].argmax()]; out.append(f"{x:.1f} from centre: top of the shoulder at height {q[2]:.1f}, y {q[1]:+.1f}")
    return "\n".join(out) + f"\nThe figure ends at the base of the neck, height {TOP:.1f}; there is no head to measure."


def arm(distance=None):
    s0, e0, w0 = (np.array(JT[k]) for k in ("Shoulder_L", "Elbow_L", "Wrist_L")); ax = e0 - s0; L = np.linalg.norm(ax); ax /= L
    fa = w0 - e0; Lf = np.linalg.norm(fa)
    if distance is None:
        return (f"The arms are held out to the sides, {np.degrees(np.arcsin(-ax[2])):.0f} degrees below level. Shoulder joint {s0[0]:.1f} from centre "
                f"at height {s0[2]:.1f}, y {s0[1]:+.1f}. Upper arm, joint to elbow, {L:.1f}; forearm, elbow to wrist, {Lf:.1f}. "
                "Give a distance along the arm from the shoulder joint for the girth there.")
    t = float(distance); o, n = (s0 + ax * t, ax) if t <= L else (e0 + fa / Lf * (t - L), fa / Lf)
    if t > L + Lf: return f"the wrist is {L + Lf:.1f} from the shoulder joint"
    u1 = np.cross(n, [0, 1, 0]); u1 /= np.linalg.norm(u1); u2 = np.cross(n, u1)
    P = cut((ARM > 0.3) & (V[:, 0] > 0), o, n); q = np.c_[(P - o) @ u1, (P - o) @ u2]; q = q[np.linalg.norm(q, axis=1) < 12]
    if len(q) < 6: return "nothing to measure there"
    H = hull(q); under = o + u1 * 0  # the section's lowest point
    low = (P[np.linalg.norm(np.c_[(P - o) @ u1, (P - o) @ u2], axis=1) < 12][:, 2]).min()
    return f"{t:.1f} along the arm from the shoulder joint, square to the arm: girth {per(H):.1f}; the underside of the arm there is at height {low:.1f}, {o[0]:.1f} from centre"


def landmarks():
    hs = np.arange(84.0, TOP - 4, 0.5); G = {h: level(h) for h in hs}; G = {h: H for h, H in G.items() if H is not None}
    g = {h: per(H) for h, H in G.items()}
    waist = min((h for h in g if 108 <= h <= 132), key=g.get); hip = max((h for h in g if 86 <= h <= 108), key=g.get)
    seat = min((h for h in G if 90 <= h <= 110), key=lambda h: G[h][:, 1].min())
    bust = max((h for h in G if waist + 4 <= h <= TOP - 8), key=lambda h: G[h][:, 1].max())
    under = min((h for h in g if waist <= h < bust), key=g.get)
    L = V[(V[:, 0] > 0) & TORSO & (V[:, 2] > waist + 4) & (V[:, 2] < TOP - 8)]; bp = L[L[:, 1].argmax()]
    mix = V[(ARM > 0.35) & (ARM < 0.65) & (V[:, 0] > 0)]; pit = mix[mix[:, 2].argmin()]
    k, a = JT["Knee_L"], JT["Ankle_L"]
    return "\n".join([
        "Standing barefoot, arms held out to the sides. Heights above the floor; x from the centre line; y forward (+) or back (-) of a plumb line through the ankle.",
        f"Natural waist (smallest girth): {g[waist]:.1f} at height {waist:.1f}",
        f"Bust (most forward): girth {g[bust]:.1f} at height {bust:.1f}; bust point {bp[0]:.1f} from centre at height {bp[2]:.1f}, y {bp[1]:+.1f}",
        f"Fullest hip: girth {g[hip]:.1f} at height {hip:.1f}; seat most prominent at the back at height {seat:.1f}",
        f"Crotch: height {CROTCH:.1f}",
        f"Armpit (lowest point of the join of arm and body): height {pit[2]:.1f}, {pit[0]:.1f} from centre, y {pit[1]:+.1f}",
        f"Knee joint: height {k[2]:.1f}. Ankle joint: height {a[2]:.1f}. Base of the neck (where the figure ends): height {TOP:.1f}",
        arm(),
    ])


num = {"type": "number"}
TOOLS = [
    ("landmarks", "The client's main measurements and where each sits: waist, bust, hip, seat, crotch, armpit, knee, ankle, and how the arms are held. Start here.", {}, []),
    ("girth", "Tape girth round the body at one height, with width, depth and where the front, back and side stand. part: body (default; arms left out) or leg (one leg, below the crotch). split_y: also divide the girth into the part in front of that plumb line and the part behind it (for example the armpit's y).", {"height": num, "part": {"type": "string"}, "split_y": num}, ["height"]),
    ("girths", "The same as girth at every level from top down to bottom, step cm apart (default 2; at most 60 levels).", {"top": num, "bottom": num, "step": num, "part": {"type": "string"}, "split_y": num}, ["top", "bottom"]),
    ("over_body", "Length over the body between two heights along a line: front (the most forward point at each height, so over the bust), back, side, centre_front or centre_back. Gives the taut tape length, the length following the surface, and the straight drop.", {"line": {"type": "string"}, "top": num, "bottom": num}, ["line", "top", "bottom"]),
    ("shoulder_line", "The top of the shoulder from the neck out to the arm: its height and how far forward it is, at each distance from the centre line (start, end, step in cm; default 4 to 22 by 1).", {"start": num, "end": num, "step": num}, []),
    ("arm", "With no distance: how the arm is held and its lengths. With a distance in cm along the arm from the shoulder joint: the arm's girth there, square to the arm.", {"distance": num}, []),
]
FN = {"landmarks": landmarks, "girth": lambda height, part="body", split_y=None: girth_at(height, split_y, part), "girths": girths, "over_body": over_body, "shoulder_line": shoulder_line, "arm": arm}
if len(sys.argv) > 2 and sys.argv[2] == "--try":
    for call in sys.argv[3:]:
        name, _, args = call.partition(":"); print(f"--- {call}\n{FN[name](**json.loads(args or '{}'))}")
    sys.exit()
for raw in sys.stdin:
    try: m = json.loads(raw)
    except Exception: continue  # noqa: BLE001
    if "id" not in m: continue
    method, res, err = m.get("method"), None, None
    if method == "initialize":
        res = {"protocolVersion": m.get("params", {}).get("protocolVersion", "2024-11-05"), "capabilities": {"tools": {}}, "serverInfo": {"name": "tape", "version": "1"}}
    elif method == "tools/list":
        res = {"tools": [{"name": n, "description": d, "inputSchema": {"type": "object", "properties": p, "required": r}} for n, d, p, r in TOOLS]}
    elif method == "tools/call":
        try: res = {"content": [{"type": "text", "text": str(FN[m["params"]["name"]](**m["params"].get("arguments", {})))}]}
        except Exception as e: res = {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True}  # noqa: BLE001
    elif method == "ping": res = {}
    else: err = {"code": -32601, "message": "unknown method"}
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": m["id"], **({"result": res} if err is None else {"error": err})}) + "\n"); sys.stdout.flush()
