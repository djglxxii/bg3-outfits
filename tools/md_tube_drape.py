"""Bunch a knit tube round a limb in Marvelous Designer: leg warmers, slouch socks, pushed-up sleeves, scrunched cuffs.
The method that gave the Pop Princess warmers (passed in game 2026-12-03, 1.0.0.8; the method is
.claude/skills/bg3-outfit-blender/references/marvelous-designer.md, the tool's quirks docs/drape-tools.md). Three steps, each its own command; every file goes in one folder under reference/game/ (the avatar
holds the game's body triangles, so the folder must stay out of Git).

1. The avatar: the limb as it is worn in the workbench (skin piece, sock, shoe...) plus the body above it, one side.
     tools\\bin\\blender.cmd --background <workbench.blend> --python tools/md_tube_drape.py --
         avatar out=<dir> pieces=SH_Leg_Skin,SH_Sock,... [body=HUM_F_NKD_Body_A_Mesh] [side=L] [body_top=0.80]
   Prints the room round the limb's axis at each height, to choose the tube's heights from.
2. The tube: a straight tube round the limb, cut open down the back, three pieces stacked: BAND (the elastic grip,
   frozen in MD), TOP and LOW (LOW is the one lengthened, so it bunches above whatever stops it: shoe, wrist).
     python tools/md_tube_drape.py tube out=<dir> zb=0.15 zm=0.32 zt=0.52 [band=0.02] [circ=0.44] [ease=0.010] [band_ease=0.004]
   Heights in metres (workbench z); ease = how far the tube stands off the limb, band_ease the band's.
3. The drape (MD open with the md-mcp listener on 127.0.0.1:7421): a new project, the avatar, the tube, sewn, the band
   frozen, the fabric on, settled, then LOW lengthened by each factor in turn, an OBJ exported after each.
     python tools/md_tube_drape.py drape out=<dir> tag=t15 [fabric=V2_Cut_Sew_Knit_LowGaugeKnit_1]
         [factors=160,220,280,340] [width=85] [pd=8] [thick=15] [settle=300] [frames=250]
   Writes <dir>/drape-<tag>-<factor>.obj. The warmers' pick (C): low-gauge knit, width 85%, particles 8 mm, collision
   thickness 15 mm, factor 280.
   The folds depend on the path: C came from 100 -> 160 -> 220 -> 280; going straight to 280 gave other folds (12 mm
   apart on average, the same envelope). Keep the steps, and keep the drape the user picked: a rerun is a new drape.
Then an item script reads the drape: tools/pop_princess_md_warmer.py is the worked example (UVs from the pattern,
weld, smooth, Solidify, mirror, clearance, crossings, the GR2-safe UV snap).
"""
import json
import math
import socket
import subprocess
import sys
import uuid
from pathlib import Path

FABRICS = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/"
try:
    import bpy  # noqa: F401
    ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
except ImportError:
    bpy = None
    ARGS = sys.argv[1:]
CMD = ARGS[0] if ARGS else ""
OPT = dict(a.split("=", 1) for a in ARGS[1:] if "=" in a)
OUT = Path(OPT.get("out", ".")).resolve()


def avatar():
    """The worn limb and the body above it, one side, as an OBJ in MD's frame (x, z, y)."""
    pieces = OPT["pieces"].split(",")
    sign = 1.0 if OPT.get("side", "L") == "L" else -1.0
    top_z = float(OPT.get("body_top", 0.80))
    V, F = [], []

    def add(ob, keep):
        M = ob.matrix_world
        idx = {}
        for p in ob.data.polygons:
            pts = [M @ ob.data.vertices[i].co for i in p.vertices]
            c = sum(pts, pts[0] * 0) / len(pts)
            if not keep(c):
                continue
            f = []
            for i, q in zip(p.vertices, pts):
                if i not in idx:
                    idx[i] = len(V)
                    V.append(q)
                f.append(idx[i])
            F.append(f[::-1])                          # (x, z, y) is a mirror: reverse the winding
    first = bpy.data.objects[pieces[0]]
    top = max((first.matrix_world @ v.co).z for v in first.data.vertices if sign * (first.matrix_world @ v.co).x > 0)
    for n in pieces:
        add(bpy.data.objects[n], lambda c: sign * c.x > 0)
    add(bpy.data.objects[OPT.get("body", "HUM_F_NKD_Body_A_Mesh")], lambda c: sign * c.x > 0 and top - 0.01 < c.z < top_z)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "avatar.obj", "w") as fh:
        for p in V:
            fh.write(f"v {p.x:.6f} {p.z:.6f} {p.y:.6f}\n")
        for f in F:
            fh.write("f " + " ".join(str(i + 1) for i in f) + "\n")
    print(f"OUT avatar {len(V)} vertices, {len(F)} faces -> {OUT / 'avatar.obj'} (first piece's top z {top:.3f})")
    low = [p for p in V if p.z < top]
    ax = []
    for z in (0.20, 0.30, 0.40):
        r = [p for p in low if abs(p.z - z) < 0.012]
        if r:
            ax.append((sum(p.x for p in r) / len(r), sum(p.y for p in r) / len(r)))
    cx, cy = sum(a for a, _ in ax) / len(ax), sum(b for _, b in ax) / len(ax)
    for z in [k / 50 for k in range(1, 31)]:
        r = [p for p in V if abs(p.z - z) < 0.004]
        if r:
            print(f"OUT z {z:.2f}: furthest from the axis {max(math.hypot(p.x - cx, p.y - cy) for p in r) * 1000:.0f} mm")


def tube():
    """A straight tube round the avatar: rings every 5 mm following the limb's centre, cut open down the back."""
    import numpy as np
    zb, zm, zt = float(OPT["zb"]), float(OPT["zm"]), float(OPT["zt"])
    band, circ = float(OPT.get("band", 0.02)), float(OPT.get("circ", 0.44))
    ease, band_ease, N, DZ = float(OPT.get("ease", 0.010)), float(OPT.get("band_ease", 0.004)), 72, 0.005
    P = np.array([[float(t) for t in l.split()[1:4]] for l in open(OUT / "avatar.obj") if l.startswith("v ")])[:, [0, 2, 1]]
    zs = np.arange(zb, zt + 1e-9, DZ)
    C, R = [], []
    for z in zs:
        r = P[np.abs(P[:, 2] - z) < 0.008]
        c = (r[:, :2].min(0) + r[:, :2].max(0)) / 2
        C.append(c)
        R.append(np.hypot(*(r[:, :2] - c).T).max() + (band_ease if z > zt - band - 0.005 else ease))
    C, R = np.array(C), np.array(R)
    for _ in range(3):                                 # smooth the centre line; the radius never shrinks below its ring's
        C[1:-1] = (C[:-2] + 2 * C[1:-1] + C[2:]) / 4
        R[1:-1] = np.maximum(R[1:-1], (R[:-2] + 2 * R[1:-1] + R[2:]) / 4)
    out, vi = [f"# tube circ {circ}"], 1
    for name, lo, hi in (("BAND", zt - band, zt), ("TOP", zm, zt - band), ("LOW", zb, zm)):
        ks = [k for k, z in enumerate(zs) if lo - 1e-9 <= z <= hi + 1e-9]
        out += [f"o {name}", f"g {name}"]
        grid = {}
        for a, k in enumerate(ks):
            for j in range(N + 1):                     # j = N repeats j = 0's place: the cut down the back
                th = 2 * math.pi * j / N - math.pi / 2 + (0.002 if j == 0 else -0.002 if j == N else 0)
                out.append(f"v {C[k, 0] + R[k] * math.cos(th):.6f} {zs[k]:.6f} {C[k, 1] + R[k] * math.sin(th):.6f}")
                out.append(f"vt {circ * j / N:.6f} {zs[k] - lo:.6f}")
                grid[a, j] = vi
                vi += 1
        for a in range(len(ks) - 1):
            for j in range(N):
                q = [grid[a, j], grid[a, j + 1], grid[a + 1, j + 1], grid[a + 1, j]][::-1]
                out.append("f " + " ".join(f"{i}/{i}" for i in q))
    (OUT / "tube.obj").write_text("\n".join(out) + "\n")
    print(f"OUT tube {len(zs)} rings, radius {R.min() * 1000:.0f}-{R.max() * 1000:.0f} mm -> {OUT / 'tube.obj'}")


def md(code, timeout=900):
    """Run code inside MD through the md-mcp listener; return its result dict."""
    s = socket.create_connection(("127.0.0.1", 7421), timeout=timeout)
    s.sendall((json.dumps({"id": uuid.uuid4().hex, "method": "execute_python", "params": {"code": code}}) + "\n").encode())
    buf = b""
    while not buf.endswith(b"\n"):
        c = s.recv(1 << 20)
        if not c:
            break
        buf += c
    r = json.loads(buf)
    return r.get("result", r)


RESET = """
import utility_api, import_api, ApiTypes, pattern_api
utility_api.NewProject()                               # a clean scene: earlier imports leave meshes the cloth collides with
o = ApiTypes.ImportExportOption()
o.ImportObjectType = 0; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bAddArrangementPoints = False
a = import_api.ImportOBJ(D + "/avatar.obj", o)         # a limb-only avatar can't take arrangement points (a dialog blocks)
o = ApiTypes.ImportExportOption()
o.ImportObjectType = 2; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bTrace2DPatternsUVMap = True; o.bAdd = True
import_api.ImportOBJ(D + "/tube.obj", o)               # returns False, but makes the patterns, placed where the tube is
result = dict(avatar=a, patterns=pattern_api.GetPatternCount())
"""
SIM = """
import export_api, pattern_api, fabric_api, utility_api, ApiTypes, time
log = {}
n = pattern_api.GetPatternCount(); log["patterns"] = n
BAND, TOP, LOW = 0, 1, 2
for p in range(n):
    pattern_api.AddSeamlinePairGroup(p, 0, p, 2, True, False)      # each piece's back seam
pattern_api.AddSeamlinePairGroup(BAND, 3, TOP, 1, True, False)      # band's lower edge to TOP's upper edge
pattern_api.AddSeamlinePairGroup(TOP, 3, LOW, 1, True, False)
names = [fabric_api.GetFabricName(i) for i in range(fabric_api.GetFabricCount(False))]
stem = FABRIC.split("/")[-1][:-5]
if stem in names:
    fi = names.index(stem)
else:
    fabric_api.AddFabric(FABRIC); fi = fabric_api.GetFabricCount(False) - 1
log["fabric"] = fabric_api.GetFabricName(fi)
for p in range(n):
    fabric_api.AssignFabricToPattern(fi, p, 1)
    pattern_api.SetParticleDistanceOfPattern(p, PD)                 # MD's 20 mm lets the limb show through
    pattern_api.SetAddlThicknessCollision(p, THICK)                 # what stacks the rolls (2.5 mm gives thin scrunch)
pattern_api.SetPatternFreeze(BAND, True)                           # the elastic grip
for p in (TOP, LOW):
    pattern_api.SetWidthShrinkagePercentage(p, float(WIDTH))        # narrowed onto the limb
utility_api.SetSimulationQuality(0, 0)                             # CPU: the GPU solver stopped with an error dialog
def export(name):
    e = ApiTypes.ImportExportOption()
    e.bExportGarment = True; e.bExportAvatar = False; e.bThin = True; e.bSingleObject = False
    e.scale = 1.0; e.axisX = 0; e.axisY = 1; e.axisZ = 2
    export_api.ExportOBJ(D + "/drape-" + TAG + "-" + name + ".obj", e)
t = time.time(); utility_api.Simulate(SETTLE); log["settle_s"] = round(time.time() - t, 1)
export("100")
for f in FACTORS:
    pattern_api.SetHeightShrinkagePercentage(LOW, float(f))         # over 100% lengthens LOW: it must fold
    t = time.time(); utility_api.Simulate(FRAMES); log["sim_" + str(f) + "_s"] = round(time.time() - t, 1)
    export(str(f))
result = log
"""


def drape():
    d = OUT.as_posix()
    head = (f"D = {d!r}; TAG = {OPT.get('tag', 'a')!r}; FABRIC = {FABRICS + OPT.get('fabric', 'V2_Cut_Sew_Knit_LowGaugeKnit_1') + '.zfab'!r}; "
            f"FACTORS = [{OPT.get('factors', '160,220,280,340')}]; WIDTH = {float(OPT.get('width', 85))}; "
            f"PD = {float(OPT.get('pd', 8))}; THICK = {float(OPT.get('thick', 15))}; "
            f"SETTLE = {int(OPT.get('settle', 300))}; FRAMES = {int(OPT.get('frames', 250))}\n")
    print("OUT reset", md(f"D = {d!r}\n" + RESET, 300))
    print("OUT drape", md(head + SIM, 1800))


if CMD == "avatar":
    if bpy is None:
        raise SystemExit("avatar runs inside Blender: tools\\bin\\blender.cmd --background <blend> --python tools/md_tube_drape.py -- avatar ...")
    avatar()
elif CMD == "tube":
    tube()
elif CMD == "drape":
    drape()
else:
    raise SystemExit(__doc__)
