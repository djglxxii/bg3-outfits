"""How far the skin, or a garment's mesh, lies inside the game's own cloth colliders, over the animations that fold a hip.

A simulated skirt rests on the body's collider set (HUM_F_NKD_Body_ClothCollider), so what stands outside that set shows
through the skirt. The set covers the hips by 7 mm or more in walk, run and sprint, but the body's outer buttock swells
past it in a crouch: 8 mm in the sneak pose, 12 in the jump's crouch, 17 in InspectingCorpse, 28 sitting on the ground
[measured]; Sock Hop 1.0.0.1 showed the first of those in game. Adding colliders there made the run and the sneak walk
clip more in game (1.0.0.2; cause not known). What works on paper is to cover that skin with a mesh that stays inside the
game's set: the same shape, its weights half toward the thigh bone. In game nothing showed over such bloomers on the skirt
simulated as drawn, and some did on the skirts moved by a proxy (1.0.0.3; docs/validation.md, "Sock Hop rough test").
The method: .claude/skills/bg3-outfit-blender/references/cloth.md §8.

  python tools/cloth_cover.py                                      the HUM_F body's thighs and hips (the `Thighs` region)
  python tools/cloth_cover.py projects/<slug>/art/mesh/HUM_F.glb <ending of a mesh's name> [least_mm=7]

Plain Python. The poses are the game's, in reference/game/anims-bulk/dae (extracted DAE, see tools/anim_poses.py). The
7 mm default is what walk, run and sprint have, where the game showed nothing [measured; using it as the aim is mine].
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import anim_poses as ap  # noqa: E402
import cloth_colliders as cc  # noqa: E402

BULK = ROOT / "reference/game/anims-bulk/dae"
ANIMS = dict(walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01", sprint="LOCO_Sprint_F_Combat_01", sneak="STAT_Sneak_Combat_01_Loop",
             sneak_walk="LOCO_Sneak_F_Combat_01", sneak_start="STAT_Sneak_Combat_01_Start", sneak_end="LOCO_Sneak_F_Combat_01_End",
             jump="CMBT_Skill_JumpFlight_01_Cast", landing="CMBT_Skill_JumpFlight_Peace_01_Recover", fall="LOCO_Fall_Normal_01_EndHard",
             pick_up="CMBT_Skill_PickUp_01_Attack", assist="CMBT_Skill_Assist_Low_01", corpse="CUST_KneelingBesideCorpse_01_Loop",
             inspect="CUST_InspectingCorpse_01", praying="CUST_Praying_01", sit_ground="CUST_SittingGround_01",
             flowers="CUST_TendingToFlowersGround_01")
BODY_BANK = ROOT / "reference/game/vanilla/banks/Shared/Public/Shared/Content/Assets/Characters/Humans/[PAK]_Female_Body/_merged.lsx"
BODY_SET = "36550e8b-4302-b290-954d-626f53ee7c91"
THIGHS = 185                                                      # COLOR_0 green of the `Thighs` region


def accessor(g, raw, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    f = np.dtype({5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}[a["componentType"]])
    n = {"VEC4": 4, "VEC3": 3, "VEC2": 2, "SCALAR": 1}[a["type"]]
    step, off = v.get("byteStride", f.itemsize * n), v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.array([np.frombuffer(raw, f, n, off + step * k) for k in range(a["count"])])


def load(path, ending):
    """Positions, joints, weights and joint names of a mesh in a .gltf or .glb (game frame, metres)."""
    blob = path.read_bytes()
    if path.suffix == ".glb":
        size = int.from_bytes(blob[12:16], "little")
        g, raw = json.loads(blob[20:20 + size]), blob[28 + size:]
    else:
        g = json.loads(blob)
        raw = (path.parent / g["buffers"][0]["uri"]).read_bytes()
    m = next(m for m in g["meshes"] if m["name"].endswith(ending) and "LOD" not in m["name"])
    node = next((n for n in g["nodes"] if "mesh" in n and g["meshes"][n["mesh"]] is m), {})
    A = m["primitives"][0]["attributes"]
    W = accessor(g, raw, A["WEIGHTS_0"]).astype(float)
    W /= W.sum(1, keepdims=True)
    names = [g["nodes"][j]["name"] for j in g["skins"][node.get("skin", 0)]["joints"]]
    code = np.round(accessor(g, raw, A["COLOR_0"])[:, 1].astype(float)).astype(int) if "COLOR_0" in A else None
    return accessor(g, raw, A["POSITION"]).astype(float), accessor(g, raw, A["JOINTS_0"]).astype(int), W, names, code


def skin(P, J, W, names, deltas):
    M = np.array([deltas[n] for n in names])
    v = np.c_[P, np.ones(len(P))]
    return sum(W[:, i:i + 1] * np.einsum("nij,nj->ni", M[J[:, i]], v)[:, :3] for i in range(W.shape[1]))


def margin(pts, segments):
    """How far each point lies under the colliders' surface; negative where it stands out."""
    best = np.full(len(pts), -9.0)
    for (a, ra), (b, rb) in segments:
        e = b - a
        L = e @ e
        t = np.clip(((pts - a) @ e) / L, 0, 1) if L > 1e-9 else np.zeros(len(pts))
        best = np.maximum(best, ra + t * (rb - ra) - np.linalg.norm(pts - (a + t[:, None] * e), axis=1))
    return best


def cover(P, J, W, names, frames=16):
    """{animation: least margin of each vertex} under the body's own set."""
    skel = ap.Skeleton("HUM_F")
    spheres = cc.read_bank(BODY_BANK)[BODY_SET]["spheres"]
    out = {}
    for name, file in ANIMS.items():
        an = ap.Animation(BULK / f"HUM_F_Rig_DFLT_{file}.dae")
        least = np.full(len(P), 9.0)
        for t in np.linspace(0, an.length, frames):
            d = ap.world_deltas(skel, an, t)
            at = {s["name"]: ((d[s["bone"]] @ skel.bind[s["bone"]] @ np.array([*s["position"], 1]))[:3], s["radius"]) for s in spheres}
            least = np.minimum(least, margin(skin(P, J, W, names, d), [(at[a["name"]], at[(b or a)["name"]]) for a, b in cc.capsules(spheres)]))
        out[name] = least
    return out


if __name__ == "__main__":
    opts = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    rest = [a for a in sys.argv[1:] if "=" not in a]
    aim = float(opts.get("least_mm", 7)) / 1000
    if rest:
        P, J, W, names, _ = load(Path(rest[0]), rest[1])
    else:
        P, J, W, names, code = load(ROOT / "reference/game/bodies/HUM_F/HUM_F_NKD_Body_A.gltf", "")
        keep = code == THIGHS
        P, J, W = P[keep], J[keep], W[keep]
    by = cover(P, J, W, names)
    z = P[:, 1]
    bands = [(lo, hi) for lo, hi in ((.50, .74), (.74, .86), (.86, .91), (.91, .96), (.96, 1.01), (1.01, 1.06), (1.06, 1.14)) if ((z >= lo) & (z < hi)).any()]
    print("least margin in mm by height (z)      " + "".join(f"{lo:.2f}-{hi:.2f} " for lo, hi in bands))
    for name, m in by.items():
        print(f"  {name:12s}                        " + "".join(f"{1000 * m[(z >= lo) & (z < hi)].min():9.0f} " for lo, hi in bands))
    worst = np.min(list(by.values()), axis=0)
    for lo, hi in bands:
        b = (z >= lo) & (z < hi)
        print(f"  z {lo:.2f}-{hi:.2f}: {(worst[b] < aim).sum()} of {b.sum()} vertices under {1000 * aim:.0f} mm in some pose, least {1000 * worst[b].min():.0f}")
