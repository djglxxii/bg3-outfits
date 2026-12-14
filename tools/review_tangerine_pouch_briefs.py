"""Review the upper-edge repair in the exported briefs against the HUM_F rest body."""
from pathlib import Path
from mathutils import Vector
import bpy
import numpy as np
import sys
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.claude/skills/bg3-outfit-blender/scripts'))
import rakelib
out=root/'projects/tangerine-tide-pouch-test/review'
body=bpy.data.objects['HUM_F_NKD_Body_A_Mesh']
bpy.ops.import_scene.gltf(filepath=str(out.parent/'art/mesh/HUM_F.glb'))
brief=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.endswith('_Briefs'))
skirt=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.endswith('_Skirt'))
def tree(o):
    me=o.data
    me.calc_loop_triangles()
    return BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],
                                [t.vertices[:] for t in me.loop_triangles],all_triangles=True)
tr=tree(brief)
print('REST',len(tr.overlap(tree(body))),len(tr.overlap(tree(skirt))))
scene=bpy.context.scene
for o in scene.objects:
    if o.type=='MESH':
        o.hide_render=o not in (brief,body)
brief.name='Test01_Briefs'
rakelib.render_raking([brief.name],out/'raking')
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading
sh.light,sh.color_type,sh.show_cavity,sh.show_backface_culling='STUDIO','MATERIAL',True,False
scene.display.render_aa='8'
scene.render.film_transparent=False
scene.world=scene.world or bpy.data.worlds.new('Studio')
scene.world.use_nodes=False
scene.world.color=(.88,.88,.88)
scene.view_settings.view_transform='Standard'
for o,c in [(body,(.59,.55,.52,1)),(brief,(.24,.32,.42,1))]:
    o.data.materials.clear()
    m=bpy.data.materials.new('Study')
    m.diffuse_color=c
    o.data.materials.append(m)
cd=bpy.data.cameras.new('review')
cd.type='ORTHO'
cam=bpy.data.objects.new('review',cd)
scene.collection.objects.link(cam)
scene.camera=cam
scene.render.resolution_percentage=100
w,h=410,330
scene.render.resolution_x=w
scene.render.resolution_y=h
scene.render.image_settings.file_format='PNG'
for mode in ('worn','off','edge'):
    cd.ortho_scale=.46 if mode!='edge' else .155
    body.hide_render=mode=='off'
    result=[]
    for direction in [(0,1,0),(1,0,0),(0,-1,0),(-1,0,0)]:
        d=Vector(direction)
        cam.location=Vector((0,0,1.04) if mode!='edge' else (.116,.046,1.108))+d*5
        cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        tmp=Path(bpy.app.tempdir)/'brief-test.png'
        scene.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(str(tmp))
        arr=np.empty(w*h*4,dtype=np.float32)
        im.pixels.foreach_get(arr)
        result.append(arr.reshape(h,w,4)[:,::-1])
        bpy.data.images.remove(im)
    im=bpy.data.images.new(mode,width=4*w,height=h,alpha=True)
    im.pixels.foreach_set(np.concatenate(result,axis=1).ravel())
    im.filepath_raw=str(out/('test01-'+mode+'.png'))
    im.file_format='PNG'
    im.save()

