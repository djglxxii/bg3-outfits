"""Aerobics sweatbands, stage 3 input: the female heads that wear the HUM_F fit, against a headband.

HUM_F's fit is worn by human, elf, half-elf, drow and tiefling females (DefaultParent), each with their own heads.
For every head in reference/game/workbench/build-aerobics-sweatbands/heads/ (HUM/ELF/HEL/TIF_F_NKD_Head_*, glTF
conversions of the game's GR2s), this reports how the given headband object sits on it:
- the head's Head_M against the workbench armature's (the band is rigid to Head_M);
- crossings of the band with the head and scalp, and with the ears (meshlib.crossings);
- the band's smallest clearance from the skull, and how far the ears reach into the band's height span;
and writes the skull envelope over all heads (the largest radius at each angle and height round the band's axis),
which tools/create_aerobics_sweatbands.py fits the band to.

  blender.cmd --background <a blend with the headband> --python-exit-code 1
      --python tools/measure_aerobics_heads.py -- [--band AER_Headband]
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
import meshlib as ml  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BAND = ARGS[ARGS.index("--band") + 1] if "--band" in ARGS else "AER_Headband"
# --import <glTF>: measure a band read from a glTF instead (a vanilla circlet, for comparison); no envelope then
IMPORT = (ROOT / ARGS[ARGS.index("--import") + 1]) if "--import" in ARGS else None
HEADS = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads"
CACHE = ROOT / "reference/game/workbench/build-aerobics-sweatbands/heads-envelope.npz"
REPORT = ROOT / "projects/aerobics-sweatbands/review" / (f"heads-check-{IMPORT.stem}.json" if IMPORT else "heads-check.json")
SKIP = ("Eyes", "Tearline", "Eyelashes", "Eyeshadow", "Mouth_Interior", "_LOD")
rig = bpy.data.objects["Armature"]
if IMPORT:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(IMPORT))
    band = next(o for o in bpy.data.objects if o not in before and o.type == "MESH" and o.name.startswith(IMPORT.stem)
                and "_LOD" not in o.name)
    BAND = band.name
else:
    band = bpy.data.objects[BAND]
band_V, band_F = ml.world_mesh(band, triangles=True)
BV = np.array([tuple(v) for v in band_V])
# the band's frame: a vertical axis through the middle of its outline, angle 0 toward the face
centre = (BV[:, :2].min(0) + BV[:, :2].max(0)) / 2
FRONT = 1.0                                                   # the face is toward +y in this workbench


def polar(P):
    d = P[:, :2] - centre
    return np.arctan2(d[:, 0], d[:, 1] * FRONT), np.hypot(d[:, 0], d[:, 1])


b_ang, b_r = polar(BV)
ANG = np.linspace(-math.pi, math.pi, 181)                     # 2 degree steps
Z = np.arange(1.66, 1.84, 0.002)
skull_env = np.full((len(ANG), len(Z)), np.nan)
ear_env = np.full((len(ANG), len(Z)), np.nan)
race_env = {}


def envelope(env, P):
    a, r = polar(P)
    ia = np.clip(np.round((a + math.pi) / (2 * math.pi) * (len(ANG) - 1)).astype(int), 0, len(ANG) - 1)
    iz = np.round((P[:, 2] - Z[0]) / 0.002).astype(int)
    ok = (iz >= 0) & (iz < len(Z))
    for i, k, x in zip(ia[ok], iz[ok], r[ok]):
        if not env[i, k] >= x:
            env[i, k] = x


def band_span(a):
    """The band's lowest and highest z near angle a (its height span there)."""
    near = np.abs((b_ang - a + math.pi) % (2 * math.pi) - math.pi) < 0.05
    return BV[near, 2].min(), BV[near, 2].max(), b_r[near].min()


rows = []
for path in sorted(HEADS.glob("*_F_NKD_Head_*.gltf")):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    new = [o for o in bpy.data.objects if o not in before]
    head_rig = next(o for o in new if o.type == "ARMATURE")
    off = (rig.matrix_world @ rig.data.bones["Head_M"].head_local) - \
          (head_rig.matrix_world @ head_rig.data.bones["Head_M"].head_local)
    # only the head's own meshes: the glTF importer adds an "Icosphere" bone shape
    meshes = [o for o in new if o.type == "MESH" and o.name.startswith(path.stem) and not any(s in o.name for s in SKIP)]
    skull = [o for o in meshes if "Ears" not in o.name]
    ears = [o for o in meshes if "Ears" in o.name]
    parts = {"band": (band_V, band_F)}
    for o in skull + ears:
        parts[o.name] = ml.world_mesh(o, triangles=True)
    _, pairs = ml.crossings(parts, against=[o.name for o in skull + ears])
    skull_hits = sum(n for (a, b), n in pairs.items() if a == "band" and any(b == o.name for o in skull))
    ear_hits = sum(n for (a, b), n in pairs.items() if a == "band" and any(b == o.name for o in ears))
    SP = np.vstack([np.array([tuple(v) for v in parts[o.name][0]]) for o in skull])
    envelope(skull_env, SP)
    race = path.stem[:3]
    race_env.setdefault(race, np.full((len(ANG), len(Z)), np.nan))
    envelope(race_env[race], SP)
    gap_mm = min(ml.clearance(band_V, ml.tree(*ml.world_mesh(o)))[0] for o in skull)
    ear_reach = None
    if ears:
        EP = np.vstack([np.array([tuple(v) for v in parts[o.name][0]]) for o in ears])
        envelope(ear_env, EP)
        ea, er = polar(EP)
        reach = []
        for a in np.radians(np.arange(-150, 151, 5)):
            near = np.abs((ea - a + math.pi) % (2 * math.pi) - math.pi) < 0.05
            if not near.any():
                continue
            lo, hi, rin = band_span(a)
            inside = near & (EP[:, 2] > lo) & (EP[:, 2] < hi) & (er > rin)
            if inside.any():
                reach.append(float((EP[inside, 2].max() - lo) * 1000))
        ear_reach = round(max(reach), 1) if reach else 0.0
    ear_top = max((max(v.z for v in parts[o.name][0]) for o in ears), default=None)
    rows.append({"head": path.stem, "head_m_offset_mm": round(off.length * 1000, 2), "skull_crossings": skull_hits,
                 "ear_crossings": ear_hits, "band_to_skull_mm": round(gap_mm, 2),
                 "ears_into_band_span_mm": ear_reach, "ear_top_z": round(ear_top, 4) if ear_top else None})
    print("OUT", json.dumps(rows[-1]))
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
CACHE.parent.mkdir(parents=True, exist_ok=True)
if not IMPORT:
    np.savez(CACHE, ang=ANG, z=Z, skull=skull_env, ears=ear_env, centre=centre,
             **{f"skull_{race}": env for race, env in race_env.items()})
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps({"band": BAND, "heads": rows}, indent=2), encoding="utf-8")
print(f"OUT wrote {CACHE.name} and {REPORT}")
