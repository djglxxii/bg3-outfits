"""Read-only rest and motion checks for the copper study, adapted from check_tangerine_tide_blockout."""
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

body=bpy.data.objects['HUM_F_NKD_Body_A_Mesh']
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


items={o.name[6:]:load(o) for o in bpy.context.scene.objects if o.name.startswith('Study_')}
v,t,w=load(body)
z=v[:,2]-min(v[:,2])
hands=w[:,[i for i,b in enumerate(bones) if 'Wrist' in b or 'Finger' in b]].sum(1)>.5
gear=['Mount','Bag','Flap','Keeper0','Keeper1','Ring0','Ring1']
rest={k:tree(p,tr) for k,(p,tr,_) in items.items()}
rest['body']=tree(v,t)
stats={}
for a,b in [('Tee','body'),('Tee','Skirt'),('Skirt','body'),('Briefs','Skirt'),('Bag','Skirt'),('Mount','Skirt'),('Mount','Bag'),('BootUpper','BootSole'),('Ring0','Keeper0'),('Ring1','Keeper1')]:
    stats[a+' / '+b]=len(rest[a].overlap(rest[b]))
for k in ['Tee','Skirt','BootUpper','BootSole']:
    import bmesh
    bm=bmesh.new()
    bm.from_mesh(bpy.data.objects['Study_'+k].data)
    stats[k+' boundary edges']=sum(e.is_boundary for e in bm.edges)
    bm.free()
print('REST',stats,flush=True)
runs=ap.loop_files('HUM_F')
for a,n in [('sneak','LOCO_Sneak_F_Combat_01'),('sneak_idle','STAT_Sneak_Combat_01_Loop')]:
    runs.append((a,a,'HUM_F',ROOT/f'reference/game/anims/HUM_F_Rig_DFLT_{n}.dae'))
skel=ap.Skeleton('HUM_F')
result={}
for label,tag,rig,path in runs:
    an=ap.Animation(path)
    frames=np.arange(0,an.length,1/15)
    counts=dict(frames=len(frames),hand_gear=0,hand_skirt=0,boot_boot=0,leg_gear=0,leg_skirt=0)
    for time in frames:
        x=sl.game_mats(ap.world_deltas(skel,an,float(time)),bones)
        q=sl.deform(v,w,x)
        hand=tree(q,subset(t,hands))
        leg=tree(q,subset(t,(z>.8)&(z<1.11)&~hands))
        posed={k:tree(sl.deform(p,wt,x),tr) for k,(p,tr,wt) in items.items() if k in gear+['Skirt']}
        counts['hand_gear']+=any(hand.overlap(posed[k]) for k in gear)
        contacts=[k for k in gear if leg.overlap(posed[k])]
        for k in contacts:
            counts[k]=counts.get(k,0)+1
        counts['leg_gear']+=bool(contacts)
        counts['hand_skirt']+=bool(hand.overlap(posed['Skirt']))
        counts['leg_skirt']+=bool(leg.overlap(posed['Skirt']))
        boots=[]
        for k in ['BootUpper','BootSole']:
            p,tr,wt=items[k]
            pp=sl.deform(p,wt,x)
            boots.append([tree(pp,subset(tr,p[:,0]*side>0)) for side in (1,-1)])
        counts['boot_boot']+=any(l[0].overlap(r[1]) for l in boots for r in boots)
    print(label,counts,flush=True)
    result[label]=counts
(ROOT/'projects/tangerine-tide/review/copper-blockout/checks.json').write_text(json.dumps(dict(rest_pairs=stats,motion=result),indent=1)+'\n')

