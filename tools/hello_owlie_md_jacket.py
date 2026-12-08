"""Hello Owlie jacket, made in Marvelous Designer (test item, 2026-12-07): put the pattern on and drape it.

The pieces and seams come from tools/hello_owlie_md_jacket_prep.py (Larian's coat pattern, flattened at our hem and
cuff lines, seams relaxed to their lengths on the coat). The steps are the general ones in
.claude/skills/bg3-outfit-blender/scripts/mdsew.py (marvelous-designer.md Â§8); this script keeps the jacket's own pieces,
fabrics and settings.

  python tools/hello_owlie_md_jacket.py place [dry=1] [tag=a] [pd=6] [steps=100,300,600]
      clean scene, the avatar (rest pose), each piece imported where it was placed, sewn by position, quilted knit for
      the shell and rib for the bands, simulated on the CPU, each frame's thin drape written
  python tools/hello_owlie_md_jacket.py measure [tag=a]
      each piece at each saved frame: stretch against the pattern, gap to the skin, how far it moved

  ... body=m: on Body Type 2 (stage D, 2026-12-08): the pieces and avatar from tools/hello_owlie_md_jacket_prep_m.py
      (reference/game/hello-owlie/md-jacket-m/), the same pattern simulated at its grade (grade.json: each piece's
      width and height shrinkage multiplied by its across and up grade)

MD (2025.2) must be open with the md-mcp listener on (port 7421).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import mdsew  # noqa: E402
from mdsew import md  # noqa: E402

D = ROOT / "reference/game/hello-owlie/md-jacket"
if any(a == "body=m" for a in sys.argv[2:]):
    D = ROOT / "reference/game/hello-owlie/md-jacket-m"
AVATAR = D / "avatar.obj"
GRADE = json.loads((D / "grade.json").read_text()) if (D / "grade.json").exists() else {}
ORDER = ["cuff_l", "cuff_r", "back", "front_l", "front_r", "sleeve_l", "sleeve_r", "collar", "hem_band",
         ]
NAMES = {n: n.replace("_", " ").title() for n in ORDER}
FAB = "C:/Users/Public/Documents/MarvelousDesigner/New Assets/Fabric/"
FABRICS = [FAB + "V2_Cut_Sew_Knit_QuiltedKnit_1.zfab", FAB + "V2_Cut_Sew_Knit_Rib_1.zfab", FAB + "V2_Cut_Sew_Knit_Neoprene_Scuba_1.zfab"]
# collarfab=scuba: the collar draped as neoprene, standing as a bomber's rib collar folded double and interfaced does;
# as one-layer rib (Strengthened) its fronts folded out flat onto the chest (drape v; the user in game, 2026-12-07: "no
# actual collar ... no physical collar flap"). Its maps still paint it rib.
# MD's tracer refused the right cuff ("Could not recognize UV borderline", 2026-12-07) though it took the left: the right
# cuff is MD's mirror of the left (marvelous-designer.md §8), which lands in the mirrored place
MIRRORS = []            # was [("cuff_r", "cuff_l")]: not needed once the cuffs were written as triangles (2026-12-07)
MD_ORDER = mdsew.placed_order(ORDER, MIRRORS)
CLEAN = "C:/Program Files/Marvelous Designer Enterprise Network Offline/Preset/Project/MD/Untitled_MD.zprj"  # MD's empty project
EMPTY = "C:/Program Files/Marvelous Designer Enterprise Network Offline/Preset/Project/MD/Untitled_MD.zprj"   # MD's own empty start
RIB = {"hem_band", "cuff_l", "cuff_r", "collar"}
# particle distance (mm), per piece: the game mesh is the drape's own triangles. At 6 mm everywhere the jacket came to
# 122k triangles against the live jacket's 5.7k (2026-12-07); the narrow rib pieces keep a finer grid [mine: 18 / 8]
COLLAR = set()                   # the rib collar sits on the neckline, no layer over the body
STRONG = {"collar", "hem_band", "cuff_l", "cuff_r"}  # MD's Strengthen: a bomber's rib collar and hem band are rib folded double, firmer than
                                 # one layer (the single rib collar slumped at the back and its ends crossed; the hem
                                 # band's free ends twisted out, 2026-12-07)
# the sleeve's end is gathered into the cuff: MD elastic on the sleeve's cuff line, its length the cuff's cut. Without it
# the quilted sleeve held its 223 mm and stretched the rib open to 172 mm, a loose tube (drape p, 2026-12-07)
CUFF_CUT = 0.145                 # the cuffs' cut round (m) [mine]: her wrist is 117-140 mm round; cut at 175 mm they stood
                                 # 40-60 mm off it and slid onto the hand (drape k, 2026-12-07). The prep places them at
                                 # 175 (MD's tracer refused a cuff placed far bigger round than its pattern), so the cut
                                 # comes from the width shrinkage; the sleeve's 201 mm end gathers into it

MIRROR_PLACE = (mdsew.PLACE
                .replace("names_now = list(ORDER)", "names_now = [n for n in ORDER if n not in dict(MIRRORS)]")
                .replace("pattern_api.DeletePatternPiece(names_now.index(gone)); names_now.remove(gone)", "pass"))
"""PLACE for pieces whose mirror is never imported: ORDER lists the imported pieces, then each mirror is made."""
SIMULATE = """
import pattern_api, fabric_api, utility_api, export_api, ApiTypes, time
log = {}
log["sewn"] = [pattern_api.AddSeamlinePairGroup(a, la, b, lb, True, same) for a, la, b, lb, same in PAIRS]
for p, l, total in ELASTIC:
    pattern_api.SetPatternPieceElastic(p, l, True)
    pattern_api.SetPatternPieceElasticTotalLength(p, l, total)
    if ELASTIC_STRENGTH:
        pattern_api.SetPatternPieceElasticStrength(p, l, ELASTIC_STRENGTH)
log["elastic"] = ELASTIC
fis = []
for path in FABRICS:
    stem = path.split("/")[-1][:-5]
    names = [fabric_api.GetFabricName(i) for i in range(fabric_api.GetFabricCount(False))]
    if stem in names:
        fis.append(names.index(stem))
    else:
        fabric_api.AddFabric(path); fis.append(fabric_api.GetFabricCount(False) - 1)
log["fabrics"] = [fabric_api.GetFabricName(i) for i in fis]
for p in range(pattern_api.GetPatternCount()):
    fabric_api.AssignFabricToPattern(fis[FAB_OF[p]], p, 1)
    pattern_api.SetParticleDistanceOfPattern(p, PD_OF[p])
    pattern_api.SetPatternLayer(p, LAYER[p])
utility_api.SetSimulationLayerBasedCollisionDetection(True)
for p in STRONG:
    pattern_api.SetPatternStrengthen(p, True)
for p, (w, h) in enumerate(SHRINK):
    if abs(w - 100) > .05 or abs(h - 100) > .05:
        pattern_api.SetWidthShrinkagePercentage(p, w); pattern_api.SetHeightShrinkagePercentage(p, h)
utility_api.SetSimulationQuality(0, 0)
def export(name):
    e = ApiTypes.ImportExportOption()
    e.bExportGarment = True; e.bExportAvatar = False; e.bThin = True; e.bSingleObject = False
    e.scale = 1.0; e.axisX = 0; e.axisY = 1; e.axisZ = 2
    export_api.ExportOBJ(DRAPE + name + ".obj", e)
export("start")
done = 0
for n in STEPS:
    t = time.time(); utility_api.Simulate(n - done); log["sim_" + str(n) + "_s"] = round(time.time() - t, 1)
    done = n
    export(str(n))
export_api.ExportZPrjW(ZPRJ, False)
result = log
"""


def opts():
    return dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a)


def shrink_wh(fit, o):
    """(width %, height %) per piece: `mdsew.shrinkage`, and the cuffs cut to CUFF_CUT round (their pattern's x is round)."""
    base = mdsew.shrinkage(fit, MD_ORDER) if o.get("shrink", "1") == "1" else [100.0] * len(MD_ORDER)
    cut = float(o.get("cuff", CUFF_CUT * 1000)) / 1000
    O = json.loads((D / "outlines.json").read_text())
    out = []
    for n, w in zip(MD_ORDER, base):
        k = 1.0
        if n.startswith("cuff"):
            xs = [q[0] for q in O[n]["points"]]
            k = cut * 1000 / (max(xs) - min(xs))
        g = GRADE.get(n, {"u": 1.0, "v": 1.0})
        wh = (w * k, w) if o.get("cuffaxis", "w") == "w" else (w, w * k)
        out.append((round(wh[0] * g["u"], 2), round(wh[1] * g["v"], 2)))
    return out


def elastic(pairs, o):
    """(piece, line, total length mm) for each sleeve line sewn to a cuff: gathered to the cuff's cut."""
    if o.get("elastic", "0") != "1":          # off: MD elastic on the sewn line did not gather the quilted sleeve (drape q)
        return []
    cut = float(o.get("cuff", CUFF_CUT * 1000))
    out = []
    for a, la, b, lb, _ in pairs:
        na, nb = MD_ORDER[a], MD_ORDER[b]
        if na.startswith("sleeve") and nb.startswith("cuff"):
            out.append((a, la, cut))
        elif nb.startswith("sleeve") and na.startswith("cuff"):
            out.append((b, lb, cut))
    return out


def place(o):
    O = json.loads((D / "outlines.json").read_text())
    seams = [tuple(s) for s in json.loads((D / "seams.json").read_text())]
    names = [NAMES[n] for n in MD_ORDER]
    r = md(mdsew.md_vars(CLEAN=CLEAN, AVATAR=AVATAR.as_posix(), OBJS=[f"{D.as_posix()}/{n}.obj" for n in ORDER if n not in dict(MIRRORS)],
                         ORDER=[n for n in ORDER if n not in dict(MIRRORS)] + [g for g, _ in MIRRORS], MIRRORS=MIRRORS, NAMES=names) + MIRROR_PLACE, 900)
    if r.get("error"):
        raise SystemExit(r["error"])
    pieces = r["result"]["pieces"]
    pairs, fit, report = mdsew.sew_by_position(O, pieces, MD_ORDER, seams, by="arc", slack=10.0,
                                              prefer={n: mdsew.uv_winding(D / f"{n}.obj") for n in MD_ORDER})
    for n in MD_ORDER:
        f, sc = fit[n], fit[n]["scale"]
        print(f"{n}: {len(f['lines'])} traced lines; MD's piece is {100 * (1 / sc[0] - 1):+.2f}% across, "
              f"{100 * (1 / sc[1] - 1):+.2f}% up against the draft; its points within {f['worst']:.1f} mm of the outline")
    print("\n".join(report))
    (D / "placed.json").write_text(json.dumps(pieces))
    if o.get("dry") == "1":
        return
    tag = o.get("tag", "a")
    head = mdsew.md_vars(DRAPE=f"{D.as_posix()}/drape-{tag}-", ZPRJ=f"{D.as_posix()}/jacket-md-{tag}.zprj",
                         FABRICS=FABRICS, FAB_OF=[2 if n == "collar" and o.get("collarfab", "scuba") == "scuba" else 1 if n in RIB else 0 for n in MD_ORDER], PAIRS=pairs,
                         LAYER=[1 if n in COLLAR else 0 for n in MD_ORDER],
                         STRONG=[i for i, n in enumerate(MD_ORDER) if n in STRONG and o.get("strong", "1") == "1"], PD_OF=[float(o.get("pdrib", 8)) if n in RIB else float(o.get("pd", 18)) for n in MD_ORDER],
                         SHRINK=shrink_wh(fit, o), ELASTIC=elastic(pairs, o), ELASTIC_STRENGTH=float(o.get("estrength", 0)),
                         STEPS=[int(s) for s in o.get("steps", "100,300,600").split(",")])
    r = md(head + SIMULATE, 3000)
    print("MD", r.get("error") or r["result"])


def measure(o):
    tag = o.get("tag", "a")
    frames = [(fr, D / f"drape-{tag}-{fr}.obj") for fr in ["start"] + o.get("steps", "100,300,600").split(",")]
    print("\n".join(mdsew.measure_lines(mdsew.measure_drape(frames, AVATAR), frames)))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "place":
        place(opts())
    elif cmd == "measure":
        measure(opts())
    else:
        raise SystemExit(__doc__)
