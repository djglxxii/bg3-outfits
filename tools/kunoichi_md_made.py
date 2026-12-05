"""Kunoichi top, made to measure: the pieces in Marvelous Designer (after tools/kunoichi_md_pattern.py wrote them).

  python tools/kunoichi_md_made.py build      clear MD's pieces, build the seven from outlines.json and sew them
  python tools/kunoichi_md_made.py import     clear MD's pieces and import the seven (MD's tracer needs trued outlines)
  python tools/kunoichi_md_made.py lines      the traced lines of each piece, named by where they run on the form
  python tools/kunoichi_md_made.py sew        name the pieces and sew them (darts, band to panel, hem bands, nape)
  python tools/kunoichi_md_made.py place [dry=1] [tag=a] [pd=6] [steps=100,300,600]
                                              put it on: body + pieces imported where drafted, seams sewn as runs of
                                              traced lines, satin, her left side over her right, simulated, saved
  python tools/kunoichi_md_made.py measure [tag=a]   each piece at each saved frame: stretch against the pattern,
                                              gap to the skin, how far it moved from where it was drafted

MD (2025.2) must be open with the md-mcp listener on (port 7421); the pieces imported in this order:
0 panel_l, 1 panel_r, 2 band_r, 3 band_l, 4 hem_l, 5 hem_r, 6 back_l (`import` below).

build, place and measure are the general steps in .claude/skills/bg3-outfit-blender/scripts/mdsew.py
(references/marvelous-designer.md §8); this script keeps the top's own pieces, names, seams and settings. import,
lines and sew are the earlier route (pieces traced from their UVs, seams found in 3D), which the method advises against.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdsew  # noqa: E402
from mdsew import md  # noqa: E402
D = ROOT / "reference/game/kunoichi/md-made"
ORDER = ["panel_l", "panel_r", "band_r", "band_l", "hem_l", "hem_r", "back_l"]


LINES = mdsew.READ_LINES


IMPORT = """
import pattern_api, import_api, ApiTypes, json
while pattern_api.GetPatternCount() > 0:
    pattern_api.DeletePatternPiece(pattern_api.GetPatternCount() - 1)
for n in ORDER:
    o = ApiTypes.ImportExportOption()
    o.ImportObjectType = 2; o.scale = 1000.0; o.axisX = 0; o.axisY = 1; o.axisZ = 2; o.bTrace2DPatternsUVMap = True; o.bAdd = True
    import_api.ImportOBJ(D + "/" + n + ".obj", o)
out = []
for p in range(pattern_api.GetPatternCount()):
    d = json.loads(pattern_api.GetPatternInputInformation(p))["Pattern InputInformation"][0]
    out.append([round(q["Line length"], 1) for q in d["LineList"][1:]])
result = out
"""


def read_obj(name):
    V, T = [], []
    for line in open(D / f"{name}.obj"):
        if line.startswith("v "):
            V.append([float(t) for t in line.split()[1:4]])
        elif line.startswith("vt "):
            T.append([float(t) for t in line.split()[1:3]])
    return np.array(V)[:, [0, 2, 1]], np.array(T) * 1000          # back to Blender axes (m); UV in mm


def lines_3d(info):
    """Each piece's lines as (index, length mm, 3D start, 3D end), matching MD's 2D points to the piece's UVs (MD keeps
    their orientation; the box moved to its origin). The Symmetry copy has no file: the mirror of its source."""
    out = {}
    for name, d in zip(ORDER, info):
        V, T = read_obj(name)
        pts = np.array(d["pts"])
        TT = T - T.mean(0)
        best = None
        for deg in np.arange(-20, 20.01, .25):           # MD may turn a long piece a little as it traces it
            c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg))
            P2 = (pts - pts.mean(0)) @ np.array([[c, -s_], [s_, c]]).T
            for _ in range(3):                           # the corners' centre is not the piece's: shift to the fit
                near = TT[[int(np.argmin(np.linalg.norm(TT - q, axis=1))) for q in P2]]
                P2 = P2 + (near - P2).mean(0)
            e = float(np.mean([np.min(np.linalg.norm(TT - q, axis=1)) for q in P2]))
            if best is None or e < best[0]:
                best = (e, P2, deg)
        e, P2, deg = best
        at = [V[np.argmin(np.linalg.norm(TT - q, axis=1))] for q in P2]
        n = len(P2)
        out[name] = [(i, d["lens"][i], at[i], at[(i + 1) % n]) for i in range(n)]
        print(f"{name}: {n} lines, 2D points matched within {e:.1f} mm (turned {deg:+.2f} deg)")
    return out


def show(L):
    for name, ls in L.items():
        for i, n, a, b in ls:
            print(f"  {name} line {i:2d} {n:6.0f} mm  from ({100*a[0]:6.1f} {100*a[1]:6.1f} {100*a[2]+.68:6.1f})"
                  f"  to ({100*b[0]:6.1f} {100*b[1]:6.1f} {100*b[2]+.68:6.1f})  [x y pack-z cm]")


def lines_of(L, name, test):
    return [l for l in L[name] if test(l)]


def zc(q):
    return 100 * q[2] + 0.68                          # pack cm


def partner(L, line, name, used=()):
    """The line of `name` whose ends lie nearest this line's ends (either way round), and whether it runs the same way."""
    _, n, a, b = line
    best = None
    for l in L[name]:
        if l[0] in used:
            continue
        _, m, c, d = l
        same = np.linalg.norm(a - c) + np.linalg.norm(b - d)
        opp = np.linalg.norm(a - d) + np.linalg.norm(b - c)
        e = min(same, opp)
        if best is None or e < best[0]:
            best = (e, l, same <= opp)
    return best


def seams(L):
    """Whole-line seams (MD 2025.2 sews whole lines only), each partner found by where its ends lie on the form."""
    S = []
    for side in ("l", "r"):
        pl, bd, hm = f"panel_{side}", f"band_{side}", f"hem_{side}"
        inner = max(L[pl], key=lambda l: l[1])
        S.append((f"{side}: band to the panel's inner edge", pl, inner, bd))
        dart = lines_of(L, pl, lambda l: abs(zc(l[2]) - zc(l[3])) < .4 and l[1] > 80 and zc(l[2]) > 134)
        assert len(dart) == 2, dart
        S.append((f"{side}: side dart", pl, dart[0], pl, dart[1]))
        hem = max(lines_of(L, pl, lambda l: zc(l[2]) < 131.5 and zc(l[3]) < 131.5), key=lambda l: l[1])
        S.append((f"{side}: panel hem to the hem band", pl, hem, hm))
        bend = min(lines_of(L, bd, lambda l: zc(l[2]) < 131.5 and zc(l[3]) < 131.5 and 20 < l[1] < 50), key=lambda l: -l[1])
        S.append((f"{side}: band end to the hem band", bd, bend, hm))
    for l in lines_of(L, "panel_l", lambda l: abs(l[2][0]) < .004 and abs(l[3][0]) < .004 and l[2][1] < -.05 and l[1] < 15):
        S.append(("strap ends at the nape", "panel_l", l, "panel_r"))
    out = []
    for s_ in S:
        if len(s_) == 5:
            what, a, la, b, lb = s_
            same = np.linalg.norm(la[2] - lb[2]) < np.linalg.norm(la[2] - lb[3])
            out.append((what, a, la, b, lb, bool(same), 0.0))
        else:
            what, a, la, b = s_
            e, lb, same = partner(L, la, b)
            out.append((what, a, la, b, lb, bool(same), float(e)))
    return out


SEW = """
import pattern_api
res = []
for a, la, b, lb, same in PAIRS:
    res.append(pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same))
for i, n in enumerate(NAMES):
    pattern_api.SetPatternPieceName(i, n)
result = dict(sewn=res, groups=pattern_api.GetSeamlinePairGroupCount())
"""


# --- built from the outlines (MD's UV tracer split edges at points of its own, and differently left and right) ---------
BUILD_ORDER = ["panel_l", "panel_r", "band_l", "band_r", "hem_l", "hem_r", "back_l"]
NAMES = {"panel_l": "Panel L", "panel_r": "Panel R", "band_l": "Band and collar L", "band_r": "Band and collar R",
         "hem_l": "Hem band L", "hem_r": "Hem band R", "back_l": "Back band"}
LAYOUT = {"panel_l": (30, 0), "panel_r": (-300, 0), "band_l": (60, 560), "band_r": (-560, 560),
          "hem_l": (30, -90), "hem_r": (-300, -90), "back_l": (-120, -170)}          # 2D board, mm [mine]


def seam_spec():
    """(piece A, corner, corner, piece B, corner, corner): A's first corner sews to B's first, the second to the second."""
    S = []
    for s_ in ("l", "r"):
        S += [(f"panel_{s_}", "hem_in", "notch", f"band_{s_}", "notch", "nape_seam"),         # band to the inner edge
              (f"panel_{s_}", "dart_lo", "dart_tip", f"panel_{s_}", "dart_hi", "dart_tip"),  # the side dart
              (f"panel_{s_}", "hem_in", "hem_side", f"hem_{s_}", "in_top", "side_top"),       # hem band to the hem
              (f"band_{s_}", "hem_seam", "notch", f"hem_{s_}", "in_bot", "in_top"),          # the hem band's end to the band
              (f"band_{s_}", "hem_seam", "hem_free", f"hem_{'r' if s_ == 'l' else 'l'}", "notch", "side_bot")]
        # the band's lapped end caught in the other side's hem band along the bottom edge (drape d; until drape b its end
        # was sewn on the hem band's top; in drape c it ran down over it free and curled out at her side)
    S.append(("panel_l", "strap_in", "strap_out", "panel_r", "strap_in", "strap_out"))      # the straps' ends (the knot)
    return S


def build():
    O = json.loads((D / "outlines.json").read_text())
    pieces, pairs = mdsew.build_plan(O, BUILD_ORDER, NAMES, LAYOUT, seam_spec())
    r = md(mdsew.md_vars(PIECES=pieces, PAIRS=pairs) + mdsew.BUILD)
    if r.get("error"):
        raise SystemExit(r["error"])
    res = r["result"]
    for n, lens in zip(BUILD_ORDER, res["lines"]):
        cn = O[n]["corners"]
        print(f"{n}: {len(lens)} lines for {len(cn)} corners: " + ", ".join(
            f"{cn[i]}>{cn[(i + 1) % len(cn)]} {l:.0f}" for i, l in enumerate(lens)))
    for (a, a1, a2, b, b1, b2), (ia, la, ib, lb, same), ok in zip(seam_spec(), pairs, res["sewn"]):
        print(f"sew {a} {a1}>{a2} ({res['lines'][ia][la]:.0f} mm) to {b} {b1}>{b2} ({res['lines'][ib][lb]:.0f} mm): {ok}")
    print("seam groups", res["groups"])


# --- put on: the pieces imported where they were drafted on the form, sewn by where their lines run ------------------
# MD 2025.2 can't set a piece's place in 3D, and the workbench body (above the hips) takes no arrangement points. The
# tracer's import places each piece as drafted and keeps its outline, but splits the edges at points of its own; each
# drafted seam is sewn here as the runs of traced lines along it, paired by where they lie (0..1 along the seam).
AVATAR = ROOT / "reference/game/kunoichi/md-top/avatar.obj"       # the body above the hips, the necks' field, a head
FABRIC = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/V2_Woven_Satin_1.zfab"

# the tracer split the right panel's inner edge 18.5 mm above the hem (the left one's splits sit at the corners): the right
# panel is MD's mirror copy of the left, which lands where the right panel was drafted (same 3D bounds, mirrored);
# and the left band's seam came out 494 mm (the right band's 501, as drafted): the left band is the right one's mirror
MIRRORS = [("panel_r", "panel_l"), ("band_l", "band_r")]
MD_ORDER = mdsew.placed_order(BUILD_ORDER, MIRRORS)


def place(opts):
    O = json.loads((D / "outlines.json").read_text())
    names = [NAMES[n] for n in MD_ORDER]
    if opts.get("reuse") == "1":                 # the pieces are already in MD: read them again
        pieces = md(LINES)["result"]
    else:
        r = md(mdsew.md_vars(CLEAN=(D / "kunoichi-top-made-to-measure.zprj").as_posix(), AVATAR=AVATAR.as_posix(),
                             OBJS=[f"{D.as_posix()}/{n}.obj" for n in BUILD_ORDER], ORDER=BUILD_ORDER,
                             MIRRORS=MIRRORS, NAMES=names) + mdsew.PLACE, 900)
        if r.get("error"):
            raise SystemExit(r["error"])
        pieces = r["result"]["pieces"]
    pairs, fit, report = mdsew.sew_by_position(O, pieces, MD_ORDER, seam_spec())
    for n in MD_ORDER:
        f, sc = fit[n], fit[n]["scale"]
        print(f"{n}: {len(f['lines'])} traced lines; MD's piece is {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up against the draft; its points within {f['worst']:.1f} mm of the draft's outline")
    print("\n".join(report))
    if opts.get("dry") == "1":
        return
    layer = [1 if n.endswith("_l") and n != "back_l" else 0 for n in MD_ORDER]
    frozen = [MD_ORDER.index(n) for n in ("hem_l", "hem_r", "back_l")]
    tag = opts.get("tag", "a")
    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/kunoichi-top-made-on-body-{tag}.zprj",
                         FABRIC=FABRIC, PAIRS=pairs, LAYER=layer, FROZEN=frozen, PD=float(opts.get("pd", 6)),
                         STEPS=[int(s) for s in opts.get("steps", "100,300,600").split(",")])
    r = md(head + mdsew.SIMULATE, 3000)
    print("MD", r.get("error") or r["result"])


def measure(opts):
    tag = opts.get("tag", "a")
    frames = [(fr, D / f"drape-{tag}-{fr}.obj") for fr in ["start"] + opts.get("steps", "100,300,600").split(",")]
    print("\n".join(mdsew.measure_lines(mdsew.measure_drape(frames, AVATAR), frames, height_offset_cm=.68)))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "import":
        print(md(f"D = {D.as_posix()!r}; ORDER = {ORDER!r}" + chr(10) + IMPORT))
    elif cmd == "lines":
        show(lines_3d(md(LINES)["result"]))
    elif cmd in ("sew", "plan"):
        L = lines_3d(md(LINES)["result"])
        pairs = []
        for what, a, la, b, lb, same, e in seams(L):
            print(f"{what}: {a} line {la[0]} ({la[1]:.0f} mm) to {b} line {lb[0]} ({lb[1]:.0f} mm, "
                  f"{100 * (la[1] / lb[1] - 1):+.1f}%), {'same' if same else 'opposite'} way; ends {1000 * e:.0f} mm apart")
            pairs.append((ORDER.index(a), la[0], ORDER.index(b), lb[0], same))
        if cmd == "sew":
            names = ["Panel L", "Panel R", "Band R", "Band L", "Hem band L", "Hem band R", "Back band"]
            print("MD", md(f"PAIRS = {pairs!r}; NAMES = {names!r}" + chr(10) + SEW))
    elif cmd == "measure":
        measure(dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a))
    elif cmd == "place":
        place(dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a))
    else:
        raise SystemExit(__doc__)
