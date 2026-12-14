"""Tangerine Tide copper sheet, disposable proportion study only.
Run on clean HUM_F_reference.blend. No garment source or shipping meshes are overwritten.
Reuses the previous blockout's rest coordinates and skinlib weighting, the Y2K variant,
a copy of the selected level skirt as a sizing stand-in and Dragon Officer boot volumes.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'.claude/skills/bg3-outfit-blender/scripts'))
import skinlib as sl

base = ROOT/'projects/tangerine-tide'
work = ROOT/'reference/game/workbench'
out = base/'review/copper-blockout'
out.mkdir(parents=True, exist_ok=True)
spec = json.loads((base/'reference/pack/pieces.json').read_bytes())
st = spec['stations']
scene = bpy.context.scene
body = bpy.data.objects['HUM_F_NKD_Body_A_Mesh']
rig = body.find_armature()
assert rig.data.pose_position == 'POSE'
for obj in scene.objects:
    if obj.type == 'MESH':
        obj.hide_render = obj != body


def points(o):
    return np.array([o.matrix_world @ v.co for v in o.data.vertices])


def put(o, p):
    o.data.vertices.foreach_set('co', np.asarray(p, dtype='f').ravel())
    o.data.update()


def lift(file, name, label):
    with bpy.data.libraries.load(str(work/(file+'.blend'))) as (_, data):
        data.objects = [name]
    o = data.objects[0]
    scene.collection.objects.link(o)
    o.parent = None
    o.matrix_world = Matrix.Identity(4)
    o.name = label
    o.hide_render = o.hide_viewport = False
    o.hide_set(False)
    for m in o.modifiers:
        if m.type == 'ARMATURE':
            m.object = rig
    return o


V = points(body)
floor = V[:, 2].min()
Z = lambda cm: floor+cm*.01
bw = sl.vertex_weights(body)
src = sl.SkinSource(body, weights=bw, verts=sl.world_verts(body))
tee = lift('tangerine-tide', 'TT_TeeY2K', 'Study_Tee')
p = points(tee)
# Retain the original short tuck for the study. The full 50 mm tuck needs the final pattern.
p[:, :2] += (p[:, :2]-[0,.021])*np.clip((1.211-p[:,2])/.035,0,1)[:,None]*.025
put(tee,p)
sl.bind(tee, rig, [sl.finish(src.weights_at(Vector(q))) for q in p])
brief = lift('tangerine-tide', 'TT_Briefs', 'Study_Briefs')
sk = lift('pop-princess', 'PP_SkirtCovered', 'Study_Skirt')
p = points(sk)
# Pair the existing 32 folds. Weld the intervening return into the new face
# and keep the original sewn band, lining, closed edges and weights.
assert len(p) == 6528
for row in p[576:576+24*128].reshape(24, 128, 3):
    for block in row.reshape(16, 8, 3):
        root = block[4].copy()
        direction = root[:2]-[0, .010]
        depth = np.linalg.norm(block[3]-root)
        for j in range(8):
            q = block[j]
            u = q[:2]-[0, .010]
            shift = (min(j, 3)/6 if j < 4 else (7-j)/6)*depth
            q[:2] += (-1 if j < 4 else 1)*shift*u/np.linalg.norm(u)
        block[3] = block[4]
z = p[:, 2].copy()
p[:, 2] = np.interp(z, [.88, 1.124, 1.155], [Z(st['skirt_hem']),Z(115),Z(118)])
p[:, 0] *= np.interp(z, [.88,.99,1.10,1.155],[1.072,1.025,1.0,1.002])
p[:, 1] = .01+(p[:, 1]-.01)*np.interp(z,[.88,.99,1.1,1.155],[1.09,1.05,1.035,1.045])
# Reserve space for tee and briefs above the widest hip.
p[:,:2] += (p[:,:2]-[0,.019])*np.interp(z,[.98,1.065,1.115,1.155],[0,.042,.062,.062])[:,None]
# Fit the existing waistband to the actual tee cross sections using the
# workshop tape convention. Move lining and outer together by the same amount.
import patternlib as pl
def tape(obj,h):
    obj.data.calc_loop_triangles()
    tris=np.array([t.vertices[:] for t in obj.data.loop_triangles])
    q=pl.slice_points(points(obj),tris,h)
    return pl.hull(q)


def radial(hull,angles):
    c=np.array([0.,.022])
    q=hull-c
    a=np.arctan2(q[:,1],q[:,0])
    return np.interp(angles,a,np.linalg.norm(q,axis=1),period=2*np.pi)


a=np.arctan2(p[:,1]-.022,p[:,0])
u=np.c_[np.cos(a),np.sin(a)]
idx=np.abs(z-1.155)<.00001
start=radial(pl.hull(p[idx,:2]),a)
target=radial(tape(tee,Z(117.8)),a)+.0055
p[:,:2]+=u*((target-start)*np.interp(z,[1.095,1.124,1.155],[0,.4,1]))[:,None]
put(sk, p)
bm = bmesh.new()
bm.from_mesh(sk.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=.000001)
bm.to_mesh(sk.data)
bm.free()
sk.data.update()
# Stand-in boot volumes, no laces, moulded embellishments or straps.
boots = []
for part in ('Upper','Sole'):
    o = lift('dragon-officer','DO_Boot'+part,'Study_Boot'+part)
    boots.append(o)
    p = points(o)
    if part == 'Upper':
        z = p[:, 2].copy()
        a = np.clip((z-.25)/(.44517-.25),0,1)
        x = np.abs(p[:,0])-.099
        dip = .05*(1-np.clip(np.abs(x)/.070,0,1)**1.5)
        p[:,2] -= a*(.44517-Z(40)+dip)
        # Allow room for pull-on entry around the lower shin.
        w = np.interp(z,[.09,.15,.2,.245,.30,.35,.445],[0,.39,.433,.31,.045,-.025,-.042])
        p[:,0] += np.sign(p[:,0])*x*w
        p[:,1] += (p[:,1]+.057)*w*.75
    if part == 'Upper':
        p[:,2] -= .0018*np.clip((.08-p[:,2])/.04,0,1)
    p[:,2] += floor+.00342719
    put(o,p)

# Rounded solids for the bag, mount, flap and keepers. Not the final donor cuts.
gear = []
def finish(o, name):
    o.name = 'Study_'+name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    gear.append(o)
    return o


def box(name, pos, size, frame, radius):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    m = o.modifiers.new('Round','BEVEL')
    m.width, m.segments = radius, 5
    bpy.ops.object.modifier_apply(modifier=m.name)
    o.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix(frame).to_4x4()
    return finish(o,name)


# Drape the pouch against the measured outer pleat envelope at the left front.
P = points(sk)
theta = math.radians(44)
normal = np.array([math.sin(theta), math.cos(theta),0])
side = np.array([math.cos(theta),-math.sin(theta),0])
up = np.array([0.,0.,1.])
def reach(z):
    near = P[np.abs(P[:,2]-Z(z)) < .007]
    return float(max(near @ normal))


top = reach(116.5)
slope = max((reach(z)-top)/((116.5-z)*.01) for z in range(93,115))
vertical = (up-slope*normal)/math.hypot(1,slope)
face = (normal+slope*up)/math.hypot(1,slope)
frame = np.column_stack([side,face,vertical])
def anchor(z, off):
    return normal*(top+slope*(116.5-z)*.01)+up*Z(z)+face*off


box('Mount',anchor(116.4,.003),(.103,.012,.024),frame,.004)
box('Bag',anchor(104,.009),(.10,.018,.23*math.hypot(1,slope)),frame,.008)
box('Flap',anchor(104.3,.019),(.096,.004,.225*math.hypot(1,slope)),frame,.002)
for i,z in enumerate([st['upper_ring'],st['lower_ring']]):
    loc = anchor(z,.024)
    bpy.ops.mesh.primitive_torus_add(major_radius=.034,minor_radius=.003,major_segments=64,minor_segments=12)
    o = bpy.context.object
    o.matrix_world = Matrix.Translation(Vector(loc)) @ Matrix(np.column_stack([side,vertical,-face])).to_4x4()
    finish(o,'Ring'+str(i))
    box('Keeper'+str(i),loc+vertical*.041,(.018,.009,.024),frame,.003)
pw = sl.PointWeights([Vector(q) for q in P],sl.vertex_weights(sk))
for o in gear:
    # Each ring remains rigid. The hanging leather follows the skirt at each height.
    q=points(o)
    weights=[]
    for v in q:
        h=(v[2]-floor)*100
        if 'Ring' in o.name:
            h=(q[:,2].mean()-floor)*100
        weights.append(sl.finish(pw.at(Vector(anchor(h,.0)),k=24)))
    sl.bind(o,rig,weights)

objects = [tee,sk,brief,*boots,*gear]
for o in objects:
    for poly in o.data.polygons:
        poly.use_smooth = True
    o.data.materials.clear()
    o['stage']='Copper silhouette study 03'
bpy.context.view_layer.update()
stats={}
for o in objects:
    p=points(o)
    stats[o.name]=dict(vertices=len(p),span_mm=(np.ptp(p,axis=0)*1000).round(1).tolist(),
                       height_cm=((np.array([p[:,2].min(),p[:,2].max()])-floor)*100).round(2).tolist())
stats['slope']=slope
print('MEASURE',json.dumps(stats))
(out/'proportions.json').write_text(json.dumps(stats,indent=1)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(work/'tangerine-tide-copper-study.blend'))

