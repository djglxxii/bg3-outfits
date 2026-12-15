"""Read-only motion check of the skirt with its rings (tools/create_tangerine_tide_rings.py): hands and thighs against the
rings, their tabs and the skirt, every human and elf loop plus the sneak. A copy of tools/check_tangerine_copper.py."""
import json
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'.claude/skills/bg3-outfit-blender/scripts')]
import anim_poses as ap
import skinlib as sl
_A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
BODY = next((a.split('=', 1)[1] for a in _A if a.startswith('--body=')), 'HUM_F')   # HUM_FS: Body Type 3's workbench and loops
ZK = 1.0 if BODY == 'HUM_F' else 1.075   # the thigh zone scaled to the body (Body Type 3's skirt: hem 0.909 for 0.880, seam 1.194 for 1.124)
SFX = '' if BODY == 'HUM_F' else '-' + BODY.split('_')[1].lower()

body=bpy.data.objects[BODY + '_NKD_Body_A_Mesh']
bones=[b.name for b in body.find_armature().data.bones]
ix={b:i for i,b in enumerate(bones)}
def load(o):
    me=o.data
    me.calc_loop_triangles()
    p=np.array([o.matrix_world@v.co for v in me.vertices])
    tri=np.array([t.vertices[:] for t in me.loop_triangles])
    weights=np.zeros((len(p),len(bones)))
    for v in me.vertices:
        for g in v.groups:
            name=o.vertex_groups[g.group].name
            if name in ix:
                weights[v.index,ix[name]]=g.weight
    assert weights.sum(1).min()>.001, o.name
    weights/=weights.sum(1)[:,None]
    return p,tri,weights


def tree(p,t):
    if t.size < p.size:
        idx, inverse=np.unique(t.ravel(),return_inverse=True)
        p,t=p[idx],inverse.reshape(-1,3)
    return BVHTree.FromPolygons(p.tolist(),t.tolist(),all_triangles=True)


def subset(t,mask):
    return t[mask[t].all(1)]


items={o.name[3:] if o.name.startswith('TT_') else o.name[6:]:load(o) for o in bpy.context.scene.objects if o.name in ('TT_Skirt','TT_Rings','TT_RingTabs','TT_Tee')}
v,t,w=load(body)
z=v[:,2]-min(v[:,2])
hands=w[:,[i for i,b in enumerate(bones) if 'Wrist' in b or 'Finger' in b]].sum(1)>.5
gear=['Rings','RingTabs']
rest={k:tree(p,tr) for k,(p,tr,_) in items.items()}
_rp=items['Rings'][0]
_sp,_st,_=items['Skirt']
_cent=_sp[_st].mean(1)
from mathutils.kdtree import KDTree
_kd=KDTree(len(_rp))
for _i,_q in enumerate(_rp):
    _kd.insert(_q.tolist(),_i)
_kd.balance()
near_rings=_st[np.array([_kd.find(q.tolist())[2]<.03 for q in _cent])]
print('REST skirt triangles within 30 mm of a ring:',len(near_rings),flush=True)
rest['body']=tree(v,t)
stats={}
print('REST',stats,flush=True)
runs=ap.loop_files(BODY)
for a,n in [('sneak','LOCO_Sneak_F_Combat_01'),('sneak_idle','STAT_Sneak_Combat_01_Loop')]:
    runs.append((a,a,BODY,next(q for q in (ROOT/f'reference/game/anims/{BODY}_Rig_DFLT_{n}.dae', ROOT/f'reference/game/anims/HUM_F_Rig_DFLT_{n}.dae') if q.exists())))   # Body Type 3 has no sneak of its own: the game plays Body Type 1's
skel=ap.Skeleton(BODY)
result={}
for label,tag,rig,path in runs:
    an=ap.Animation(path)
    frames=np.arange(0,an.length,1/15)
    counts=dict(frames=len(frames),hand_gear=0,hand_skirt=0,leg_gear=0,leg_skirt=0)
    for time in frames:
        x=sl.game_mats(ap.world_deltas(skel,an,float(time)),bones)
        q=sl.deform(v,w,x)
        hand=tree(q,subset(t,hands))
        leg=tree(q,subset(t,(z>.8*ZK)&(z<1.0*ZK)&~hands))   # the thigh below the hip (the band sits on the hip by design)
        posed={k:tree(sl.deform(p,wt,x),tr) for k,(p,tr,wt) in items.items() if k in gear+['Skirt']}
        counts['hand_gear']+=any(hand.overlap(posed[k]) for k in gear)
        contacts=[k for k in gear if leg.overlap(posed[k])]
        for k in contacts:
            counts[k]=counts.get(k,0)+1
        counts['leg_gear']+=bool(contacts)
        counts['hand_skirt']+=bool(hand.overlap(posed['Skirt']))
        counts['leg_skirt']+=bool(leg.overlap(posed['Skirt']))
        counts['leg_skirt_at_rings']=counts.get('leg_skirt_at_rings',0)+bool(leg.overlap(tree(sl.deform(items['Skirt'][0],items['Skirt'][2],x),near_rings)))
    print(label,counts,flush=True)
    result[label]=counts
(ROOT/'projects/tangerine-tide-clothes/review'/('rings-motion'+SFX+'.json')).write_text(json.dumps(dict(rest_pairs=stats,motion=result),indent=1)+'\n')

