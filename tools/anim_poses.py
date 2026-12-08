"""Test poses from the game's own animations (Derethee Body Type 3, 2026-11-20).

The synthetic gait poses in check_garment.py bend the knee 35° (walk) and 60° (stride). BG3's run loops bend it
95-101° and the sprint 117°, so a garment that passes them can still clip in game. This module samples a vanilla
animation and poses the reference armature the same way.

Get an animation: find it with `python outfit.py reference --package Models --search LOCO_Run_F`, extract it
with bg3outfits.reference.extract into reference/game/anims/, and convert it with Divine
(`-a convert-model -i gr2 -o dae`). LSLib's DAE holds the bone tracks (row-major local matrices, relative to the
parent) but no skeleton, so the hierarchy and bind pose come from the body's reference glTF
(reference/game/bodies/<BODY>/<BODY>_NKD_Body_A.gltf).

Outside Blender:  python tools/anim_poses.py <anim.dae> <BODY>   prints the knee bend through the loop, and how far
                  the ankle and toes bend.
Inside Blender:   apply(rig, world_deltas(...)) poses the workbench armature (its bones keep their names).
"""
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NS = {"c": "http://www.collada.org/2005/11/COLLADASchema"}
# Blender's glTF importer: Blender (x, y, z) = glTF (x, -z, y).
GLTF_TO_BLENDER = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)


# The animation sets that move one body mesh (docs/outfit-art-workflow.md, "Game animations for pose tests"). Races that
# wear one mesh don't all share its loops: on Body Type 1 elves have their own idle and locomotion (ELF_F_Rig), while
# humans and half-elves move with HUM_F_Rig's. A garment that is clean in the human loops can clip in the elf's, and
# the other way round, so a pose check runs every set that wears the mesh. Add a body here only once the game's files
# show which rigs move it (user, 2026-12-05: "automatically check both elf and human and not just human").
# Body Type 2 (HUM_M) the same way: ELF_M_Rig has its own idle and LOCO loops; half-elf and tiefling men have none
# (TIF_M_Rig holds one NPC's walk only) and move with HUM_M_Rig's (Models.listing.txt, 2026-12-07).
MOTION_SETS = {"HUM_F": ("HUM_F", "ELF_F"), "HUM_M": ("HUM_M", "ELF_M")}
# The loops each set has of its own; every other animation is taken from the body's own rig.
OWN_LOOPS = dict(idle="IDLE_Still_Peace_01", walk="LOCO_Walk_F_Peace_01", run="LOCO_Run_F_Peace_01",
                 sprint="LOCO_Sprint_F_Combat_01")


def motion_sets(body: str) -> tuple:
    """The rigs whose loops move this body's mesh in game, the body's own first."""
    return MOTION_SETS.get(body, (body,))


def loop_files(body: str, tags=None, rigs=None, folder: Path | None = None) -> list:
    """[(label, tag, rig, path)] for each own loop of every animation set that wears the body: the label is the tag
    for the body's own rig and "<rig>:<tag>" for another (ELF_F:run). A missing file is an error, never a skipped
    loop: a check that quietly ran the human loops only is how elf-only clipping got through."""
    folder = folder or ROOT / "reference/game/anims"
    rigs = tuple(rigs) if rigs else motion_sets(body)
    found, missing = [], []
    for rig in rigs:
        for tag in (tags or OWN_LOOPS):
            if tag not in OWN_LOOPS:
                continue
            path = folder / f"{rig}_Rig_DFLT_{OWN_LOOPS[tag]}.dae"
            (found if path.exists() else missing).append((tag if rig == body else f"{rig}:{tag}", tag, rig, path))
    if missing:
        raise FileNotFoundError("Animations missing for a set that wears this mesh (extract and convert them, see this "
                                "module's docstring): " + ", ".join(str(m[3].name) for m in missing))
    return found


def _quat(m):
    r = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
    w = math.sqrt(max(0, 1 + r[0, 0] + r[1, 1] + r[2, 2])) / 2
    x = math.copysign(math.sqrt(max(0, 1 + r[0, 0] - r[1, 1] - r[2, 2])) / 2, r[2, 1] - r[1, 2])
    y = math.copysign(math.sqrt(max(0, 1 - r[0, 0] + r[1, 1] - r[2, 2])) / 2, r[0, 2] - r[2, 0])
    z = math.copysign(math.sqrt(max(0, 1 - r[0, 0] - r[1, 1] + r[2, 2])) / 2, r[1, 0] - r[0, 1])
    return np.array([w, x, y, z])


def _qmat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Skeleton:
    """The body's bone hierarchy, node-rest locals and bind-pose world matrices, from its reference glTF."""

    def __init__(self, body: str):
        g = json.loads((ROOT / f"reference/game/bodies/{body}/{body}_NKD_Body_A.gltf").read_text(encoding="utf-8"))
        nodes = g["nodes"]
        self.parent, self.local = {}, {}
        for n in nodes:
            m = np.eye(4)
            if "matrix" in n:
                m = np.array(n["matrix"], float).reshape(4, 4).T
            else:
                if "rotation" in n:
                    x, y, z, w = n["rotation"]
                    m[:3, :3] = _qmat(np.array([w, x, y, z]))
                if "scale" in n:
                    m[:3, :3] = m[:3, :3] @ np.diag(n["scale"])
                if "translation" in n:
                    m[:3, 3] = n["translation"]
            self.local[n.get("name")] = m
        for n in nodes:
            self.parent.setdefault(n.get("name"), None)
            for c in n.get("children", []):
                self.parent[nodes[c].get("name")] = n.get("name")
        skin = g["skins"][0]
        self.bones = [nodes[j]["name"] for j in skin["joints"]]
        view = g["bufferViews"][g["accessors"][skin["inverseBindMatrices"]]["bufferView"]]
        buf = g["buffers"][view["buffer"]]
        raw = (Path(f"{ROOT}/reference/game/bodies/{body}") / buf["uri"]).read_bytes()
        acc = g["accessors"][skin["inverseBindMatrices"]]
        start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
        ibm = np.frombuffer(raw, "<f4", 16 * acc["count"], start).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.bind = {b: np.linalg.inv(m.astype(float)) for b, m in zip(self.bones, ibm)}

    def chain(self, bone):
        out = []
        while bone is not None:
            out.append(bone)
            bone = self.parent.get(bone)
        return out[::-1]

    def world(self, bone, local):
        m = np.eye(4)
        for b in self.chain(bone):
            m = m @ local(b)
        return m


class Animation:
    """An LSLib DAE's bone tracks, sampled with slerp between keys."""

    def __init__(self, dae: Path):
        root = ET.parse(dae).getroot()
        self.tracks = {}
        for a in root.find("c:library_animations", NS).findall("c:animation", NS):
            srcs = {s.get("id").rsplit("-", 1)[-1]: s for s in a.findall("c:source", NS)}
            t = np.array(srcs["inputs"].find("c:float_array", NS).text.split(), float)
            m = np.array(srcs["outputs"].find("c:float_array", NS).text.split(), float).reshape(-1, 4, 4)
            self.tracks[a.get("id").removesuffix("_Transform")] = (t, m)
        self.length = max(t[-1] for t, _ in self.tracks.values())

    def local(self, bone, time, rest):
        if bone not in self.tracks:
            return rest
        t, m = self.tracks[bone]
        i = int(np.searchsorted(t, time))
        if i <= 0 or i >= len(t):
            return m[0] if i <= 0 else m[-1]
        u = (time - t[i - 1]) / (t[i] - t[i - 1])
        q0, q1 = _quat(m[i - 1]), _quat(m[i])
        if q0 @ q1 < 0:
            q1 = -q1
        out = np.eye(4)
        out[:3, :3] = _qmat((1 - u) * q0 + u * q1)
        out[:3, 3] = (1 - u) * m[i - 1][:3, 3] + u * m[i][:3, 3]
        return out


def world_pose(skel: Skeleton, anim: Animation, time: float) -> dict:
    cache = {}

    def world(b):
        if b is None:
            return np.eye(4)
        if b not in cache:
            cache[b] = world(skel.parent.get(b)) @ anim.local(b, time, skel.local[b])
        return cache[b]
    return {b: world(b) for b in skel.bones}


def knee_bend(pose: dict, side: str) -> float:
    """Degrees between the thigh and shin directions (0 = straight)."""
    h, k, a = (pose[n + "_" + side][:3, 3] for n in ("Hip", "Knee", "Ankle"))
    th, sh = (k - h) / np.linalg.norm(k - h), (a - k) / np.linalg.norm(a - k)
    return math.degrees(math.acos(max(-1.0, min(1.0, float(th @ sh)))))


def _foot_angle(pose: dict, side: str) -> float:
    k, a, t = (pose[n + "_" + side][:3, 3] for n in ("Knee", "Ankle", "Toes"))
    u, f = (k - a) / np.linalg.norm(k - a), (t - a) / np.linalg.norm(t - a)
    return math.degrees(math.acos(max(-1.0, min(1.0, float(u @ f)))))


def ankle_flex(pose: dict, bind: dict, side: str) -> float:
    """Degrees the foot has turned toward the shin since the bind pose: + up (dorsiflexed), - pointed. Measured
    between the shin (Ankle to Knee) and the foot (Ankle to Toes), so a roll of the foot counts a little too."""
    return _foot_angle(bind, side) - _foot_angle(pose, side)


def toe_bend(skel: "Skeleton", anim: "Animation", time: float, side: str) -> float:
    """Degrees the Toes bone has turned against the Ankle bone since the bind pose, about any axis."""
    d = world_deltas(skel, anim, time)
    r = np.linalg.inv(d["Ankle_" + side][:3, :3]) @ d["Toes_" + side][:3, :3]
    r = r / np.linalg.norm(r, axis=0)
    return math.degrees(math.acos(max(-1.0, min(1.0, (float(np.trace(r)) - 1) / 2))))


def world_deltas(skel: Skeleton, anim: Animation, time: float) -> dict:
    """Per bone, the world (glTF space) transform from its bind pose to the animated pose. Root motion is
    removed: the pose keeps Root_M's bind position in the horizontal plane."""
    pose = world_pose(skel, anim, time)
    shift = np.eye(4)
    if "Root_M" in pose:
        d = pose["Root_M"][:3, 3] - skel.bind["Root_M"][:3, 3]
        shift[[0, 2], 3] = -d[[0, 2]]              # glTF Y is up
    return {b: shift @ pose[b] @ np.linalg.inv(skel.bind[b]) for b in skel.bones}


def apply(rig, deltas: dict) -> None:
    """Pose a Blender armature built from the body's reference glTF: each bone's new world matrix is its
    delta (converted to Blender space) times its rest world matrix. Bones the animation doesn't know stay put."""
    import bpy
    from mathutils import Matrix
    C = Matrix(GLTF_TO_BLENDER.tolist())
    A = rig.matrix_world
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    ordered = sorted(rig.pose.bones, key=lambda p: len(p.parent_recursive))
    for pb in ordered:
        if pb.name not in deltas:
            continue
        D = C @ Matrix(deltas[pb.name].tolist()) @ C.inverted()
        pb.matrix = A.inverted() @ D @ A @ pb.bone.matrix_local
        bpy.context.view_layer.update()


def main():
    dae, body = Path(sys.argv[1]), sys.argv[2]
    skel, anim = Skeleton(body), Animation(dae)
    rest = {b: skel.world(b, lambda x: skel.local[x]) for b in skel.bones}
    drift = max(np.abs(rest[b][:3, 3] - skel.bind[b][:3, 3]).max() for b in skel.bones)
    print(f"{dae.name} on {body}: {anim.length:.3f} s, {len(anim.tracks)} tracks; node rest vs bind pose "
          f"{drift * 1000:.2f} mm; bind knee bend L {knee_bend(skel.bind, 'L'):.1f}")
    times = np.arange(0, anim.length + 1e-9, 1 / 30)
    for side in "LR":
        bends = [knee_bend(world_pose(skel, anim, t), side) for t in times]
        print(f"  knee {side} by 1/30 s:", " ".join(f"{b:.0f}" for b in bends))
    flex = [ankle_flex(world_pose(skel, anim, t), skel.bind, side) for t in times for side in "LR"]
    toes = [toe_bend(skel, anim, t, side) for t in times for side in "LR"]
    print(f"  ankle up to {max(0.0, max(flex)):.1f}, pointed to {max(0.0, -min(flex)):.1f}; toes bent to {max(toes):.1f} (degrees, either foot)")


if __name__ == "__main__":
    main()
