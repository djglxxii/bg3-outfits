"""Skin-weight helpers for BG3 garments (stage 4). Blender only.

    sys.path.insert(0, str(ROOT / ".claude/skills/bg3-outfit-blender/scripts"))
    import skinlib as sl

references/skinning.md has the method; tools/skin_dorothy_boots.py is the worked example (its blend
heights and ball position are the boots' own choices; everything here is not).

- Weights are plain dicts {bone name: weight}. `finish` keeps the top four, drops tiny ones and
  normalises, as the exporter and the game need.
- `SkinSource`: a skinned surface to copy from (the body under the garment, or a garment piece under a
  trim): the weights at the nearest point, blended over its triangle. Restrict it to what is visible
  (`hidden_by_code` drops body triangles inside a masked hide region) and to the right body part.
- `bind`: vertex groups, one Armature modifier, parented to the rig, ls_properties for export.
- `posed_samples` + `fit_to_surface`: for parts lying on a bending surface (lace facings, straps,
  eyelets, appliques). Copying the surface's weights at the nearest point is not enough, because linear
  blend skinning moves a point between the surface's vertices off the bent surface when their weights
  differ. The fit finds, per point, the weights over the same bones that best keep it at its place on
  the bent surface over a set of test poses.
- `spatial_smooth`: Gaussian-average weights over neighbours so strands that touch or cross (laces,
  fringes) move as one. Don't use it on parts that must hug a surface: they need its weights.
- `GameNormals`: posed renders with the normals the game draws (rest normals turned by the blended bone
  rotations), for any scene whose meshes the rig deforms.
- `pose_crossings` with `standard_poses`, `foot_poses`, `body_poses`: the stage-4 gate beyond
  check_garment's inside counts: triangle crossings between pieces and with the visible body in each
  pose, on the exporter's triangles. `edge_stretch`: edge lengths in a pose against rest (p1, p99, the
  largest, and where the worst edges are).
"""
from contextlib import contextmanager
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from mathutils.kdtree import KDTree

MIN_W, MAX_INF = 0.01, 4
_CHECK = {}


def check_garment():
    """The pose helpers of scripts/check_garment.py (_axes, _rotate), loaded once."""
    if not _CHECK:
        ns = {"__name__": "bg3_check_garment"}
        exec(open(Path(__file__).with_name("check_garment.py")).read(), ns)
        _CHECK.update(ns)
    return _CHECK


def smooth(t):
    """Scalar smoothstep on 0..1."""
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def add(acc, w, k=1.0):
    """acc += k * w, for weight dicts."""
    for b, x in w.items():
        acc[b] = acc.get(b, 0.0) + x * k
    return acc


def finish(w, min_w=MIN_W, max_inf=MAX_INF):
    """Drop tiny weights, keep the top four, normalize."""
    items = sorted(((b, x) for b, x in w.items() if x >= min_w), key=lambda bx: -bx[1])[:max_inf]
    total = sum(x for _, x in items)
    return {b: x / total for b, x in items}


def interp(point, tri, verts, weights):
    """Weights at a point on triangle tri (vertex indices into verts/weights), blended barycentrically."""
    a, b, c = (verts[i] for i in tri)
    bary = barycentric_transform(point, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
    lam = [max(0.0, x) for x in bary]
    total = sum(lam) or 1.0
    w = {}
    for i, l in zip(tri, lam):
        add(w, weights[i], l / total)
    return w


def world_verts(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def vertex_weights(obj):
    """Per vertex {group name: weight} of a skinned mesh (the body's own, or a bound garment piece)."""
    groups = {g.index: g.name for g in obj.vertex_groups}
    return [{groups[g.group]: g.weight for g in v.groups if g.weight > 0} for v in obj.data.vertices]


def hidden_by_code(mesh, codes, tol=2.5, attribute="Color"):
    """Triangle test: True when every corner's COLOR_0 green (x 255) is within tol of one of the hide
    codes (docs/outfit-art-workflow.md, body hide regions: feet 150.5...). Use it to keep weights from
    being copied off body skin that a mask hides, where nothing of the body shows."""
    col = mesh.color_attributes[attribute]

    def hidden(tri):
        return any(all(abs(col.data[li].color[1] * 255 - code) < tol for li in tri.loops) for code in codes)
    return hidden


class SkinSource:
    """A skinned surface to copy weights from. keep(tri, centre) chooses its triangles (loop triangles
    of obj, centre in world space): the visible skin of one leg, the piece under a trim."""

    def __init__(self, obj, keep=None, weights=None, verts=None):
        self.verts = verts if verts is not None else world_verts(obj)
        self.weights = weights if weights is not None else vertex_weights(obj)
        me = obj.data
        me.calc_loop_triangles()
        self.tris = []
        for tri in me.loop_triangles:
            c = sum((self.verts[i] for i in tri.vertices), Vector()) / 3
            if keep is None or keep(tri, c):
                self.tris.append(tuple(tri.vertices))
        self.tree = BVHTree.FromPolygons(self.verts, self.tris, all_triangles=True)

    def weights_at(self, p):
        q, _, k, _ = self.tree.find_nearest(p)
        return interp(q, self.tris[k], self.verts, self.weights)


def bind(obj, rig, weights):
    """Replace obj's vertex groups with weights (one dict per vertex), give it one Armature modifier on
    rig, parent it to rig keeping its world transform, and set ls_properties for export."""
    for vg in list(obj.vertex_groups):
        obj.vertex_groups.remove(vg)
    for m in [m for m in obj.modifiers if m.type == "ARMATURE"]:
        obj.modifiers.remove(m)
    names = sorted({b for w in weights for b in w})
    vg = {b: obj.vertex_groups.new(name=b) for b in names}
    for i, w in enumerate(weights):
        for b, x in w.items():
            vg[b].add([i], x, "REPLACE")
    obj.modifiers.new("Armature", "ARMATURE").object = rig
    world = obj.matrix_world.copy()
    obj.parent = rig
    obj.matrix_parent_inverse = rig.matrix_world.inverted() @ world @ obj.matrix_basis.inverted()
    lp = getattr(obj.data, "ls_properties", None)
    if lp is not None:
        lp.rigid, lp.cloth, lp.lod, lp.lod_distance, lp.export_order = False, False, 0, 0.0, 0
    else:
        print("OUT warning: io_scene_dos2de is not enabled; ls_properties not set on", obj.name)


def summary(obj, weights):
    """One line: vertex count, influence histogram, share per bone."""
    ninf = {}
    for w in weights:
        ninf[len(w)] = ninf.get(len(w), 0) + 1
    share = {}
    for w in weights:
        add(share, w)
    total = sum(share.values())
    return (f"{obj.name}: {len(weights)} verts, influences {dict(sorted(ninf.items()))}, "
            + ", ".join(f"{b} {x / total:.2f}" for b, x in sorted(share.items(), key=lambda bx: -bx[1])))


# ------------------------------------------------------------------------------------- fitting to a bent surface

def posed_samples(rig, surface, poses):
    """Per pose: the bound surface object's deformed world vertices and each bone's world deform matrix.
    poses: lists of (bone, axis, degrees) moves, axes from check_garment's _axes(rig) (up, forward,
    lateral). Restores the rig afterwards."""
    ns = check_garment()
    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy()) for pb in rig.pose.bones}
    pp = rig.data.pose_position
    out = []
    try:
        rig.data.pose_position = "POSE"
        for moves in poses:
            for pb in rig.pose.bones:
                pb.rotation_mode = "QUATERNION"
                pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
            for bone, axis, deg in moves:
                ns["_rotate"](rig, bone, axis, deg)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            e = surface.evaluated_get(dg)
            m = e.to_mesh()
            verts = [surface.matrix_world @ v.co for v in m.vertices]
            e.to_mesh_clear()
            mats = {pb.name: rig.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ rig.matrix_world.inverted()
                    for pb in rig.pose.bones}
            out.append((verts, mats))
    finally:
        for pb in rig.pose.bones:
            pb.rotation_mode, pb.rotation_quaternion = saved[pb.name]
        rig.data.pose_position = pp
        bpy.context.view_layer.update()
    return out


def frame(a, b, c):
    e1 = (b - a).normalized()
    n = (b - a).cross(c - a).normalized()
    return e1, n.cross(e1), n


def fit_to_surface(points, surf_verts, surf_tris, surf_weights, samples, mu=0.0003 ** 2, copy_only=False):
    """Weights that keep each point where it sits on a surface as the surface bends. Per point: its
    offset in the nearest surface triangle's frame gives a target in every sampled pose; the weights over
    the triangle's bones minimise the misfit, sum to one, stay non-negative, and lean on the copied
    weights (mu: a whole weight costs as much as a sqrt(mu) misfit, 0.3 mm by default) where the poses
    leave them free. surf_*: the surface's rest world vertices, loop triangles (vertex index triples) and
    per-vertex weights; samples: posed_samples(rig, surface, poses). Returns (weights, largest misfit in mm
    with the copied weights, and after fitting)."""
    tree = BVHTree.FromPolygons(surf_verts, surf_tris, all_triangles=True)
    weights, before, after = [], 0.0, 0.0
    for p in points:
        q, _, k, _ = tree.find_nearest(p)
        tri = surf_tris[k]
        a, b, c = (surf_verts[i] for i in tri)
        bary = barycentric_transform(q, a, b, c, Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)))
        lam = [max(0.0, x) for x in bary]
        lam = [x / (sum(lam) or 1.0) for x in lam]
        e1, e2, n = frame(a, b, c)
        d = p - q
        local = (d.dot(e1), d.dot(e2), d.dot(n))
        w0 = finish(interp(q, tri, surf_verts, surf_weights))
        cand = sorted(set(w0) | {bn for i in tri for bn in surf_weights[i]})
        A, y = [], []
        for verts, mats in samples:
            a2, b2, c2 = (verts[i] for i in tri)
            f1, f2, fn = frame(a2, b2, c2)
            target = a2 * lam[0] + b2 * lam[1] + c2 * lam[2] + f1 * local[0] + f2 * local[1] + fn * local[2]
            A.append(np.array([list(mats[bn] @ p) for bn in cand]).T)
            y.append(np.array(list(target)))
        A, y = np.vstack(A), np.concatenate(y)
        w0v = np.array([w0.get(bn, 0.0) for bn in cand])
        active = list(range(len(cand)))
        while True:
            Aa, m = A[:, active], len(active)
            K = np.zeros((m + 1, m + 1))
            K[:m, :m] = 2 * (Aa.T @ Aa + mu * np.eye(m))
            K[:m, m] = K[m, :m] = 1.0
            sol = np.linalg.solve(K, np.concatenate([2 * (Aa.T @ y + mu * w0v[active]), [1.0]]))[:m]
            if sol.min() >= 0 or m == 1:
                break
            active.pop(int(np.argmin(sol)))
        w = w0 if copy_only else finish({cand[i]: float(x) for i, x in zip(active, sol)})
        wv = np.array([w.get(bn, 0.0) for bn in cand])
        res = lambda v: float(np.linalg.norm((A @ v - y).reshape(-1, 3), axis=1).max())
        before, after = max(before, res(w0v)), max(after, res(wv))
        weights.append(w)
    return weights, round(before * 1000, 2), round(after * 1000, 2)


# ------------------------------------------------------------------------------------- skinning in numpy
# Posing many dense pieces through Blender's modifiers is slow (anim_poses.apply updates the scene once per bone).
# These deform the rest positions directly: the same linear blend skinning as the game's.

def weight_matrix(weights, bones):
    """Weight dicts as an array (vertices, bones)."""
    ix = {b: k for k, b in enumerate(bones)}
    W = np.zeros((len(weights), len(bones)))
    for i, w in enumerate(weights):
        for b, x in w.items():
            W[i, ix[b]] = x
    return W


def posed_mats(rig, bones):
    """Per bone its world deform matrix (bones, 4, 4) in the pose the rig is in now."""
    Wm, Wi = rig.matrix_world, rig.matrix_world.inverted()
    return np.array([np.array(Wm @ rig.pose.bones[b].matrix @ rig.pose.bones[b].bone.matrix_local.inverted() @ Wi)
                     for b in bones])


def bone_mats(rig, moves, bones):
    """Per bone its world deform matrix (bones, 4, 4) for a list of (bone, axis, degrees) moves. Hide or unbind the dense
    meshes first (modifier show_viewport = False): every move updates the scene. Restores the rig."""
    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.location.copy(), pb.scale.copy()) for pb in rig.pose.bones}
    pp = rig.data.pose_position
    ns = check_garment()
    try:
        rig.data.pose_position = "POSE"
        _reset_pose(rig)
        for bone, axis, deg in moves:
            ns["_rotate"](rig, bone, axis, deg)
        bpy.context.view_layer.update()
        out = posed_mats(rig, bones)
    finally:
        for pb in rig.pose.bones:
            mode, q, loc, sc = saved[pb.name]
            pb.rotation_quaternion, pb.location, pb.scale, pb.rotation_mode = q, loc, sc, mode
        rig.data.pose_position = pp
        bpy.context.view_layer.update()
    return out


def game_mats(deltas, bones):
    """The same from tools/anim_poses.py's world_deltas (glTF space) of a game animation's frame."""
    C = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], float)
    Ci = np.linalg.inv(C)
    return np.array([C @ deltas[b] @ Ci if b in deltas else np.eye(4) for b in bones])


def deform(P, W, M):
    """Rest positions (n, 3), weights (n, bones), matrices (bones, 4, 4) -> posed positions."""
    out = np.zeros((len(P), 3))
    for k in np.flatnonzero(W.any(0)):
        out += W[:, k:k + 1] * (P @ M[k, :3, :3].T + M[k, :3, 3])
    return out


def deform_normals(N, W, M):
    """Rest normals turned by the blended bone rotations, as the game shades."""
    out = np.zeros((len(N), 3))
    for k in np.flatnonzero(W.any(0)):
        out += W[:, k:k + 1] * (N @ M[k, :3, :3].T)
    return out / np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-9)


class GameNormals:
    """Draws meshes the rig deforms with the game's normals: the rest corner normals turned by each vertex's blended bone
    rotations, where Blender's own are recomputed from the bent faces and show every change in the weights' slope as a
    facet (references/skinning.md, "Test in poses"). Set the pose, then render inside `with`:

        shading = sl.GameNormals(rig)
        with shading.shown(objs):
            bpy.ops.render.render(write_still=True)

    shown() hides objs from the render, puts posed copies in their place and takes them away again afterwards. What a
    mesh's normals and weights are at rest is read once, the first time it is shown. Groups that aren't bones of the
    rig are left out; a vertex with no weight keeps Blender's normal."""

    def __init__(self, rig):
        self.rig, self.bones, self.rest = rig, [b.name for b in rig.data.bones], {}

    def _rest(self, o):
        if o.name not in self.rest:
            known = set(self.bones)
            W = weight_matrix([{b: x for b, x in w.items() if b in known} for w in vertex_weights(o)], self.bones)
            W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
            me, M = o.data, np.array(o.matrix_world.to_3x3().inverted().transposed())
            N, corner = np.empty(len(me.loops) * 3), np.empty(len(me.loops), np.int32)
            me.corner_normals.foreach_get("vector", N)
            me.loops.foreach_get("vertex_index", corner)
            N = N.reshape(-1, 3) @ M.T
            self.rest[o.name] = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9), corner, W
        return self.rest[o.name]

    def copies(self, objs):
        """Posed copies of objs, linked to the scene, in the rig's present pose. The caller removes them."""
        X = posed_mats(self.rig, self.bones)
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in objs:
            N, corner, W = self._rest(o)
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.transform(o.matrix_world)
            assert len(me.loops) == len(corner), f"{o.name}: a modifier changes its faces"
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.normals_split_custom_set(deform_normals(N, W[corner], X).tolist())
            c = bpy.data.objects.new(o.name + "_game", me)
            c.color = o.color
            bpy.context.scene.collection.objects.link(c)
            out.append(c)
        return out

    @contextmanager
    def shown(self, objs):
        objs = list(objs)
        hidden = [o.hide_render for o in objs]
        made = self.copies(objs)
        for o in objs:
            o.hide_render = True
        try:
            yield made
        finally:
            for c in made:
                me = c.data
                bpy.data.objects.remove(c)
                bpy.data.meshes.remove(me)
            for o, h in zip(objs, hidden):
                o.hide_render = h


# ------------------------------------------------------------------------------------- pose tests

def standard_poses(rig):
    """check_garment's eight poses, {name: [(bone, axis, degrees), ...]}."""
    return dict(check_garment()["_poses"](rig))


def foot_poses(rig):
    """The ankle and toe bends the Dorothy boots were tested in (2026-11-17; their fit poses too)."""
    up, forward, lateral = check_garment()["_axes"](rig)
    both = lambda bone, axis, l, r=None: [(bone + "_L", axis, l), (bone + "_R", axis, l if r is None else r)]
    return {
        "ankle-up-20": both("Ankle", lateral, 20),
        "ankle-up-25": both("Ankle", lateral, 25),
        "ankle-down-30": both("Ankle", lateral, -30),
        "ankle-roll-15": both("Ankle", forward, 15, -15),
        "ankle-roll-out-12": both("Ankle", forward, -12, 12),
        "toes-up-35": both("Toes", lateral, 35),
        "toes-up-40": both("Toes", lateral, 40),
        "toe-off": both("Ankle", lateral, -15) + both("Toes", lateral, 30),
    }


def hand_frame(rig, side):
    """The forearm and hand axes of one side, armature space, from the rest bones: the forearm (Elbow head to
    Wrist head), the radial direction (Pinky1 head to Index1 head, square to the forearm) and the palm normal
    (toward the side the middle finger curls in the rest pose). Also the elbow's hinge direction: the way the
    forearm already leans off the upper arm's line at rest."""
    b = rig.data.bones
    h = lambda n: b[f"{n}_{side}"].head_local
    a = (h("Wrist") - h("Elbow")).normalized()
    r = h("IndexFinger1") - h("PinkyFinger1")
    r = (r - a * r.dot(a)).normalized()
    p = a.cross(r).normalized()
    m = (h("MiddleFinger1") - h("Wrist")).normalized()
    c = h("MiddleFinger3") - h("MiddleFinger1")
    if p.dot(c - m * c.dot(m)) < 0:
        p = -p
    u = (h("Elbow") - h("Shoulder")).normalized()
    f = a - u * a.dot(u)
    return {"forearm": a, "radial": r, "palm": p, "upper": u, "hinge": f.normalized()}


def wrist_poses(rig, twist_share=0.5):
    """Wrist, forearm and elbow moves for anything worn on the forearm or hand (wristbands, bracers, gloves):
    flexion (+ toward the palm) and extension, radial (toward the thumb) and ulnar deviation, forearm twist
    (pronation and supination, about the forearm's axis, with twist_share of it on Elbow_Twist), elbow bends. The
    angles are this library's choice, from the usual ranges of motion (flexion 80, extension 70, radial 20, ulnar
    30, twist 60); the game's own loops (tools/anim_poses.py) say what it does. Axes come from hand_frame, so the
    two sides mirror. Pronation turns the palm toward the body's midline from the front: +angle about the
    forearm's axis on the right side and -angle on the left (the axes mirror, the sense of turn flips)."""
    F = {s: hand_frame(rig, s) for s in "LR"}
    flex = lambda s: F[s]["forearm"].cross(F[s]["palm"]).normalized()        # turns the hand toward the palm
    dev = lambda s: F[s]["forearm"].cross(F[s]["radial"]).normalized()       # turns it toward the thumb
    hinge = lambda s: F[s]["upper"].cross(F[s]["hinge"]).normalized()        # bends the elbow
    sign = {"L": -1.0, "R": 1.0}

    def both(axis, deg):
        return [(f"Wrist_{s}", axis(s), deg) for s in "LR"]

    def twist(deg):
        out = []
        for s in "LR":
            out += [(f"Wrist_{s}", F[s]["forearm"], sign[s] * deg),
                    (f"Elbow_Twist_{s}", F[s]["forearm"], sign[s] * deg * twist_share)]
        return out
    return {
        "wrist-flex-60": both(flex, 60),
        "wrist-flex-80": both(flex, 80),
        "wrist-extend-50": both(flex, -50),
        "wrist-extend-70": both(flex, -70),
        "wrist-radial-20": both(dev, 20),
        "wrist-ulnar-30": both(dev, -30),
        "wrist-flex-60-ulnar-20": both(flex, 60) + both(dev, -20),
        "wrist-extend-50-radial-15": both(flex, -50) + both(dev, 15),
        "forearm-pronate-60": twist(60),
        "forearm-supinate-60": twist(-60),
        "forearm-pronate-60-flex-50": twist(60) + both(flex, 50),
        "elbow-bend-90": [(f"Elbow_{s}", hinge(s), 90) for s in "LR"],
        "elbow-bend-130": [(f"Elbow_{s}", hinge(s), 130) for s in "LR"],
    }


def body_poses(rig):
    """Wider torso, arm and leg poses for clothes: the arm, spine and leg moves the Dorothy clothes were
    checked in (docs/outfit-art-workflow.md, "Skinning layered clothes"), plus crouch and kneel. The
    angles are the ones the doc reports; crouch and kneel are this library's choice."""
    up, forward, lateral = check_garment()["_axes"](rig)
    b = rig.data.bones

    def arm(side, toward):
        return (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized().cross(toward).normalized()
    arms = lambda toward, deg: [("Shoulder_L", arm("L", toward), deg), ("Shoulder_R", arm("R", toward), deg)]
    return {
        "arms-forward-75": arms(forward, 75),
        "arms-forward-90": arms(forward, 90),
        "arms-up-100": arms(up, 100),
        "arms-back-30": arms(forward, -30),
        "arms-down-20": arms(up, -20),
        "spine-forward-25": [("Spine1_M", lateral, 12), ("Spine2_M", lateral, 13)],
        "spine-back-15": [("Spine1_M", lateral, -7), ("Spine2_M", lateral, -8)],
        "spine-side-15": [("Spine1_M", forward, 7), ("Spine2_M", forward, 8)],
        "spine-twist-20": [("Spine1_M", up, 10), ("Spine2_M", up, 10)],
        "leg-side-30": [("Hip_L", forward, -30)],
        "leg-back-20": [("Hip_L", lateral, -20)],
        "crouch": [("Hip_L", lateral, 100), ("Hip_R", lateral, 100), ("Knee_L", lateral, -120),
                   ("Knee_R", lateral, -120), ("Ankle_L", lateral, 25), ("Ankle_R", lateral, 25)],
        "kneel": [("Hip_L", lateral, 90), ("Knee_L", lateral, -110), ("Hip_R", lateral, -10), ("Knee_R", lateral, -90),
                  ("Ankle_R", lateral, -30)],
    }


def upper_poses(rig):
    """More arm and neck poses for tops with sleeves and a neckline (first used on the Y2K tee, 2026-11-24): the arms raised
    half way forward and to the side, a T pose taken partly by the shoulder blades, the neck turned and bowed. Angles chosen here."""
    up, forward, lateral = check_garment()["_axes"](rig)
    b = rig.data.bones

    def arm(side, toward):
        return (b["Elbow_" + side].head_local - b["Shoulder_" + side].head_local).normalized().cross(toward).normalized()
    out = {f"raise-{n}-{d}": [(f"Shoulder_{s}", arm(s, tw), d) for s in "LR"] for n, tw, degs in (("fwd", forward, (45,)), ("side", up, (33, 60, 80))) for d in degs}
    out["tpose-scap"] = [(f"Scapula_{s}", arm(s, up), 12) for s in "LR"] + [(f"Shoulder_{s}", arm(s, up), 22) for s in "LR"]
    out["neck-turn-40"] = [("Neck_M", up, 20), ("Head_M", up, 20)]
    out["neck-down-25"] = [("Neck_M", lateral, 15), ("Head_M", lateral, 10)]
    return out


def _reset_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = Vector()
        pb.scale = Vector((1, 1, 1))


def pose_crossings(rig, pieces, poses, against=(), keep=None):
    """Triangle crossings in each pose, on the exporter's triangles (loop triangles of the deformed
    meshes). pieces: bound objects, tested against themselves and each other; against: objects tested
    only against the pieces (the visible body, layers underneath); keep: {object name: fn(rest loop
    triangle) -> bool} restricting which triangles count, e.g. `not hidden_by_code(...)(tri)` so the
    body under a masked region is left out. Faces that share a rest position (split normals) are
    neighbours, not crossings. Returns {pose: {"self": {name: n}, "pairs": {"a x b": n}}}, zero counts
    left out; the rig's pose is restored. Compare each pose with rest: the vanilla body crosses itself
    behind the knee, at the hip crease and arm into chest, so count those on the body too."""
    pieces, against = list(pieces), list(against)
    objs = pieces + against
    kept, keys = {}, {}
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        fn = (keep or {}).get(o.name)
        kept[o.name] = [i for i, t in enumerate(me.loop_triangles) if fn is None or fn(t)]
        if o in pieces:
            keys[o.name] = [tuple(round(c, 6) for c in o.matrix_world @ v.co) for v in me.vertices]
    saved = {pb.name: (pb.rotation_mode, pb.rotation_quaternion.copy(), pb.rotation_euler.copy(),
                       tuple(pb.rotation_axis_angle), pb.location.copy(), pb.scale.copy()) for pb in rig.pose.bones}
    pp = rig.data.pose_position
    ns = check_garment()
    out = {}
    try:
        rig.data.pose_position = "POSE"
        for pose, moves in poses.items():
            _reset_pose(rig)
            for bone, axis, deg in moves:
                ns["_rotate"](rig, bone, axis, deg)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            trees, faces = {}, {}
            for o in objs:
                e = o.evaluated_get(dg)
                m = e.to_mesh()
                m.calc_loop_triangles()
                V = [e.matrix_world @ v.co for v in m.vertices]
                F = [tuple(m.loop_triangles[i].vertices) for i in kept[o.name]]
                e.to_mesh_clear()
                trees[o.name], faces[o.name] = BVHTree.FromPolygons(V, F, all_triangles=True), F
            res = {"self": {}, "pairs": {}}
            for i, a in enumerate(pieces):
                F, key = faces[a.name], keys[a.name]
                sets = [{key[v] for v in f} for f in F]
                n = sum(1 for p, q in trees[a.name].overlap(trees[a.name]) if p < q and not (sets[p] & sets[q]))
                if n:
                    res["self"][a.name] = n
                for b in pieces[i + 1:] + against:
                    n = len(trees[a.name].overlap(trees[b.name]))
                    if n:
                        res["pairs"][f"{a.name} x {b.name}"] = n
            out[pose] = res
    finally:
        for pb in rig.pose.bones:
            mode, q, eul, aa, loc, sc = saved[pb.name]
            pb.rotation_quaternion, pb.rotation_euler, pb.rotation_axis_angle = q, eul, aa
            pb.location, pb.scale, pb.rotation_mode = loc, sc, mode
        rig.data.pose_position = pp
        bpy.context.view_layer.update()
    return out


def edge_stretch(P0, V, E, min_len=0.0015, digits=2, over=None, under=None, worst=20):
    """Edge lengths in a pose against rest, the stretch part of a pose test: P0 the rest positions and V the posed ones
    (n x 3, e.g. from deform), E the edges as vertex index pairs (m x 2: a mesh's edges, or a line's segments). Edges no
    longer than min_len at rest are left out (1.5 mm in the Y2K and Sock Hop dress checks, 0.3 mm on the scarf's small faces;
    None keeps them all). Returns dict(ratio, p1, p99, min, max): each edge's posed length over its rest length, unrounded,
    and the 1st and 99th percentiles and the extremes of those, rounded to `digits`. When an edge is longer than `over` x
    its rest length, or shorter than `under` x, "worst" holds the rest midpoints of the `worst` edges furthest off: the
    longest, or the furthest either way (|log ratio|) when under is given. Read the largest and where it is, not just p99:
    one narrow band can hold the whole strain. The Sock Hop belt beside its buckle's frame stretched 1.87 times in the sprint
    while p99 was 1.2 (references/skinning.md; tools/check_sock_hop_dress_poses.py, check_sock_hop_scarf_poses.py,
    check_y2k_tee_poses.py, check_y2k_jeans_poses.py, check_y2k_accessories_poses.py)."""
    E = np.asarray(E)
    L0 = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1)
    if min_len is not None:
        E, L0 = E[L0 > min_len], L0[L0 > min_len]
    r = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / L0
    out = dict(ratio=r, p1=round(float(np.percentile(r, 1)), digits), p99=round(float(np.percentile(r, 99)), digits),
               min=round(float(r.min()), digits), max=round(float(r.max()), digits))
    if (over is not None and r.max() > over) or (under is not None and r.min() < under):
        k = np.argsort(-np.abs(np.log(r)) if under is not None else -r)[:worst]
        out["worst"] = (P0[E[k, 0]] + P0[E[k, 1]]) / 2
    return out


def spatial_smooth(points, weights, sigma):
    """Gaussian-average weights over points within 2 sigma (m), so touching parts move together."""
    kd = KDTree(len(points))
    for i, p in enumerate(points):
        kd.insert(p, i)
    kd.balance()
    out = []
    for p in points:
        acc, tot = {}, 0.0
        for _, j, d in kd.find_range(p, 2 * sigma):
            g = np.exp(-0.5 * (d / sigma) ** 2)
            add(acc, weights[j], g)
            tot += g
        out.append(finish({b: x / tot for b, x in acc.items()}))
    return out
