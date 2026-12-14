"""Export the Tangerine Tide tee, 16-pleat skirt, briefs and pouch into the pouch test item for an in-game look
(the user, 2026-12-14: "take them to the in-game test as they are"). A copy of tools/export_tangerine_pouch_test.py with
the new tee (TT_Tee) and skirt (TT_Skirt, both skinned by tools/skin_tangerine_tide_clothes.py) in place of the
study's; the briefs and pouch are the study's, the pouch moved down with the band (fit_tangerine_tide_pouch_to_skirt.py).
Formerly: export only the reviewed Study 03 camp clothes for a hand-clearance test.
Run with tools/bin/blender.cmd -b reference/game/workbench/tangerine-tide-copper-study.blend
--python-exit-code 1 -P tools/export_tangerine_pouch_test.py. Uses the Pop Princess rough test
workflow and its unmodified test B maps. The study workbench is never saved.
"""
import json
import sys
from pathlib import Path

import bpy
import bmesh
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'.claude/skills/bg3-outfit-blender/scripts'))
import exportlib as xl
import meshlib as ml

_pj = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--project=')]
project = root/'projects'/(_pj[0] if _pj else 'tangerine-tide-pouch-test')   # --project=tangerine-tide-clothes: the real item (2026-12-14)
# --real (2026-12-14): keep the stage-5 UVs (tools/uv_tangerine_tide.py) and copy the clothes item's textured maps and
# material.json (tools/texture_tangerine_tide_clothes.py) into the test item, in place of the test swatches
REAL = '--real' in sys.argv
if REAL and project.name != 'tangerine-tide-clothes':
    import shutil
    src_art = root/'projects/tangerine-tide-clothes/art'
    for f in ('BM.png', 'NM.png', 'PM.png', 'MSK.png'):
        shutil.copyfile(src_art/'textures'/f, project/'art/textures'/f)
    shutil.copyfile(src_art/'material.json', project/'art/material.json')
module = json.loads((project/'outfit.json').read_bytes())['module']
rig = bpy.data.objects['HUM_F_NKD_Body_A_Mesh'].find_armature()
mat = bpy.data.materials.new('FitCheck')
parts = []
# Temporary swatch coordinates only. Keep every position and bone influence.
_keys = ['Tee', 'Skirt', 'Briefs', 'Rings', 'RingTabs', 'Belt', 'Buckle', 'BeltLoops']   # the pouch dropped 2026-12-14
_only = [a.split('=', 1)[1] for a in sys.argv if a.startswith('--pieces=')]
if _only:                                    # --pieces=Tee: the separate Tee and Skirt items (2026-12-14)
    _keys = [k for k in _keys if k in _only[0].split(',')]
for i, key in enumerate(_keys):
    ob = bpy.data.objects[{'Tee': 'TT_Tee', 'Skirt': 'TT_Skirt', 'Rings': 'TT_Rings', 'RingTabs': 'TT_RingTabs', 'Belt': 'TT_Belt', 'Buckle': 'TT_Buckle', 'BeltLoops': 'TT_BeltLoops'}.get(key, 'Study_'+key)]
    me = ob.data
    matrix = ob.matrix_world.copy()
    ob.parent = rig
    ob.matrix_world = matrix
    assert [m.object for m in ob.modifiers if m.type=='ARMATURE'] == [rig]
    if key in ('Briefs','Flap','Mount','Keeper0','Keeper1','Bag','Belt','Buckle','BeltLoops'):
        bm=bmesh.new()
        bm.from_mesh(me)
        if key=='Flap':
            bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000001)
        ngons=[f for f in bm.faces if len(f.verts)>4]
        if ngons:
            if me.uv_layers:
                xl.uv_ear_clip(bm,ngons)
            else:
                bmesh.ops.triangulate(bm,faces=ngons)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        bm.to_mesh(me)
        bm.free()
        me.update()
    if key == 'Briefs':
        # Same upper-edge repair as fit_tangerine_tide_underwear, export copy only.
        original=np.array([v.co[:] for v in me.vertices])
        log,cleared=ml.smooth_crossings(me,rounds=10,ring=0,factor=.2)
        shift=np.linalg.norm(np.array([v.co[:] for v in me.vertices])-original,axis=1)*1000
        print('BRIEFS',log,cleared,shift.max(),(shift>.001).sum())
        assert cleared
    for attr in list(me.color_attributes):
        me.color_attributes.remove(attr)
    if REAL:
        assert len(me.uv_layers) == 1, (key, len(me.uv_layers))
        me.uv_layers[0].name = 'UVMap'
    else:
        for layer in list(me.uv_layers):
            me.uv_layers.remove(layer)
        # Use the opaque test blocks and an oblique projection per dominant axis.
        uv = me.uv_layers.new(name='UVMap')
        centre = np.array([.42,.14 if key in ('Skirt','Briefs','Rings') else .54])
    for face in (me.polygons if not REAL else []):
        if key in ('Briefs','Flap','Mount','Keeper0','Keeper1','Bag','Belt','Buckle','BeltLoops'):
            assert len(face.loop_indices)==3
            for l,offset in zip(face.loop_indices,[(-.06,-.045),(.06,-.045),(0,.045)]):
                uv.data[l].uv = centre + offset
            continue
        n = face.normal
        axis = max(range(3),key=lambda j:abs(n[j]))
        for l in face.loop_indices:
            v = me.vertices[me.loops[l].vertex_index].co
            uv.data[l].uv = centre + np.array([v[(axis+1)%3]*(1 if n[axis]>0 else -1),
                                                 v[(axis+2)%3]])*.066
    ob.name = me.name = f'HUM_F_ARM_{module}_{key}'
    me.materials.clear()
    me.materials.append(mat)
    lp = me.ls_properties
    lp.cloth, lp.rigid, lp.lod, lp.lod_distance, lp.export_order = False,False,0,0.,i+1
    parts.append(ob)
ex = bpy.data.scenes.new('Export_'+module)
for o in parts+[rig]:
    ex.collection.objects.link(o)
bpy.context.window.scene=ex
for o in ex.objects:
    o.hide_set(False)
    o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
lp=ex.ls_properties
lp.game,lp.root_model_name,lp.xflip_on_export,lp.metadata_version='bg3',f'HUM_F_{module}_Rig',False,3
ns=xl.checks()
for o in parts:
    report=ns['check'](o.name,poses=False)
    (project/'review'/('export-check-'+o.name.split('_')[-1]+'.json')).write_text(json.dumps(report,indent=1),encoding='utf8')
    print(o.name,[c for c in report['checks'] if c['status']=='fail'].__str__()[:240])
output=project/'art/mesh/HUM_F.glb'
assert bpy.ops.export_scene.gltf(filepath=str(output),export_format='GLB',export_materials='NONE',
                               use_selection=True,use_active_scene=True,export_tangents=True,
                               export_animations=False,export_vertex_color='NONE')=={'FINISHED'}
data=output.read_bytes()
g=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
assert len(g['meshes'])==len(parts)
for m in g['meshes']:
    attr=m['primitives'][0]['attributes']
    count=g['accessors'][attr['POSITION']]['count']
    assert count<65536 and {'WEIGHTS_0','JOINTS_0','TEXCOORD_0','TANGENT'}<=set(attr)
    print('TEST',m['name'],count)

# Flat test swatches have no directional detail. At coincident seams MikkTSpace
# can cancel opposite tangents. Choose a unit direction in the local tangent plane.
data=bytearray(data)
start=28+int.from_bytes(data[12:16],'little')
def floats(i,width):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    assert a['componentType']==5126 and v.get('byteStride',4*width)==4*width
    return np.frombuffer(data,offset=start+v.get('byteOffset',0)+a.get('byteOffset',0),
                         dtype='<f4',count=a['count']*width).reshape(-1,width)


for m in g['meshes']:
    a=m['primitives'][0]['attributes']
    t=floats(a['TANGENT'],4)
    normal=floats(a['NORMAL'],3)
    for i in np.flatnonzero(np.linalg.norm(t[:,:3],axis=1)<1e-6):
        u=np.eye(3)[np.argmin(np.abs(normal[i]))]
        tangent=np.cross(normal[i],u)
        t[i,:3]=tangent/np.linalg.norm(tangent)
    assert np.allclose(np.linalg.norm(t[:,:3],axis=1),1,atol=.0001)
output.write_bytes(data)

