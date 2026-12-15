"""Read-only motion check: the briefs (Study_Briefs) against the skirt's leather (TT_Skirt regions 70, 71) in every human
and elf loop plus the sneak (the user, 2026-12-14, test 1.0.0.3: "the briefs are clipping through the skirt ... noticeably
in the back while sneaking"). Per loop: frames with a crossing, the most pairs in a frame, and where (front/back, height).
A copy of tools/check_tangerine_tide_rings.py's loop. Prints; writes review/briefs-motion.json."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / '.claude/skills/bg3-outfit-blender/scripts')]
import anim_poses as ap  # noqa: E402
import skinlib as sl
_A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BODY = next((a.split('=', 1)[1] for a in _A if a.startswith('--body=')), 'HUM_F')   # HUM_FS: Body Type 3's workbench and loops
ZK = 1.0 if BODY == 'HUM_F' else 1.075   # the thigh zone scaled to the body (Body Type 3's skirt: hem 0.909 for 0.880, seam 1.194 for 1.124)
SFX = '' if BODY == 'HUM_F' else '-' + BODY.split('_')[1].lower()  # noqa: E402

body = bpy.data.objects[BODY + '_NKD_Body_A_Mesh']
bones = [b.name for b in body.find_armature().data.bones]
ix = {b: i for i, b in enumerate(bones)}


def load(o, keep=None):
    me = o.data
    me.calc_loop_triangles()
    p = np.array([o.matrix_world @ v.co for v in me.vertices])
    tris = me.loop_triangles
    if keep is not None:
        reg = np.zeros(len(me.polygons), int)
        me.attributes['TT_Region'].data.foreach_get('value', reg)
        tris = [t_ for t_ in tris if reg[t_.polygon_index] in keep]
    tri = np.array([t_.vertices[:] for t_ in tris])
    w = np.zeros((len(p), len(bones)))
    for v in me.vertices:
        for g in v.groups:
            nm = o.vertex_groups[g.group].name
            if nm in ix:
                w[v.index, ix[nm]] = g.weight
    w /= np.maximum(w.sum(1)[:, None], 1e-9)
    return p, tri, w


def tree(p, t):
    return BVHTree.FromPolygons(p.tolist(), t.tolist(), all_triangles=True)


bp, bt, bw = load(bpy.data.objects[next((a for a in _A if not a.startswith('--')), 'Study_Briefs')])
sp, st, sw = load(bpy.data.objects['TT_Skirt'], keep=(70, 71))
print('REST pairs', len(tree(bp, bt).overlap(tree(sp, st))), flush=True)
runs = ap.loop_files(BODY)
for a, n in [('sneak', 'LOCO_Sneak_F_Combat_01'), ('sneak_idle', 'STAT_Sneak_Combat_01_Loop')]:
    runs.append((a, a, BODY, next(q for q in (ROOT / f'reference/game/anims/{BODY}_Rig_DFLT_{n}.dae', ROOT / f'reference/game/anims/HUM_F_Rig_DFLT_{n}.dae') if q.exists())))   # Body Type 3 has no sneak of its own: the game plays Body Type 1's
skel = ap.Skeleton(BODY)
out = {}
for label, tag, rig, path in runs:
    an = ap.Animation(path)
    frames = np.arange(0, an.length, 1 / 15)
    hit, most, back, zs = 0, 0, 0, []
    for time in frames:
        x = sl.game_mats(ap.world_deltas(skel, an, float(time)), bones)
        qb, qs = sl.deform(bp, bw, x), sl.deform(sp, sw, x)
        pr = tree(qb, bt).overlap(tree(qs, st))
        if pr:
            hit += 1
            most = max(most, len(pr))
            c = qb[bt[[a_ for a_, _ in pr]]].mean(1)
            back += int((c[:, 1] < 0).sum())
            zs.extend(c[:, 2].tolist())
    out[label] = dict(frames=len(frames), frames_crossing=hit, most_pairs=most,
                      share_back=round(back / max(len(zs), 1), 2),
                      z_p5_50_95=[round(float(q), 3) for q in np.percentile(zs, (5, 50, 95))] if zs else None)
    print(label, out[label], flush=True)
(ROOT / 'projects/tangerine-tide-clothes/review' / ('briefs-motion' + SFX + '.json')).write_text(json.dumps(out, indent=1) + '\n')
