"""Copper study review. Run via portable Blender on the saved study, never saves the scene."""
import math
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'projects/tangerine-tide/review/copper-blockout'
scene=bpy.context.scene
body=bpy.data.objects['HUM_F_NKD_Body_A_Mesh']
scene.render.engine='BLENDER_WORKBENCH'
sh=scene.display.shading
sh.light,sh.color_type,sh.show_cavity,sh.show_shadows='STUDIO','MATERIAL',True,False
sh.show_backface_culling=True
sh.cavity_type='BOTH'
scene.display.render_aa='8'
scene.render.film_transparent=False
scene.world=scene.world or bpy.data.worlds.new('Studio')
scene.world.use_nodes=False
scene.world.color=(.89,.87,.84)
scene.view_settings.view_transform='Standard'
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
cd=bpy.data.cameras.new('review')
cd.type='ORTHO'
cam=bpy.data.objects.new('review',cd)
scene.collection.objects.link(cam)
scene.camera=cam
colors=dict(Tee=(.88,.87,.83),Skirt=(.81,.245,.063),Briefs=(.38,.16,.08),
            BootUpper=(.285,.124,.06),BootSole=(.11,.053,.032),Ring=(.82,.82,.82),
            Mount=(.14,.06,.03),Keeper=(.21,.083,.03),Flap=(.35,.15,.07),Bag=(.18,.072,.035))
def paint(o,rgb):
    m=bpy.data.materials.new('clay')
    m.diffuse_color=(*rgb,1)
    o.data.materials.append(m)


study=[o for o in scene.objects if o.name.startswith('Study_')]
for o in study:
    paint(o,colors[o.name[6:].rstrip('01')])
    if o.name=='Study_Tee':
        # Split only the disposable review copy at the colour guide boundaries.
        bm=bmesh.new()
        bm.from_mesh(o.data)
        for h0 in (1.18,1.205,1.265,1.295,1.325,1.355,1.39,1.42):
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                                   plane_co=(0,0,h0-.00676),plane_no=(0,0,1),dist=1e-7)
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        paint(o,(.028,.076,.215))
        for poly in o.data.polygons:
            z=poly.center.z+.00676
            if any(a<z<b for a,b in [(1.18,1.205),(1.265,1.295),(1.325,1.355),(1.39,1.42)]) and abs(poly.center.x)<.165:
                poly.material_index=1
body.data.materials.clear()
paint(body,(.56,.51,.47))
# Temporary lower-leg visibility cut in render memory only.
bm=bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (body.matrix_world@v.co).z<.285],context='VERTS')
bm.to_mesh(body.data)
bm.free()
bpy.context.view_layer.update()

def shot(label,angles,mid,scale,w,h,scope='all',alone=False,x=0,y=0):
    for o in study:
        boot=o.name.startswith('Study_Boot')
        o.hide_render=o.name in hidden or (scope=='boots' and not boot) or (scope=='clothes' and boot)
    body.hide_render=alone
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    cd.ortho_scale=scale
    result=[]
    for a in angles:
        d=Vector((math.sin(math.radians(a)), math.cos(math.radians(a)),0))
        cam.location=Vector((x,y,mid))+d*5
        cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        tmp=Path(bpy.app.tempdir)/'copper-shot.png'
        scene.render.filepath=str(tmp)
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(str(tmp))
        arr=np.empty(w*h*4,dtype=np.float32)
        im.pixels.foreach_get(arr)
        result.append(arr.reshape(h,w,4)[:,::-1])
        bpy.data.images.remove(im)
    a=np.concatenate(result,axis=1)
    im=bpy.data.images.new(label,width=a.shape[1],height=h,alpha=True)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw=str(out/('03-'+label+'.png'))
    im.file_format='PNG'
    im.save()
    bpy.data.images.remove(im)


hidden=set()
shot('study',[0,45,90,180,-90],.79,1.66,452,1080)
shot('clothes',[0,90,180,-90],1.23,.79,520,650,'clothes')
shot('off',[0,45,180],1.23,.79,520,650,'clothes',True)
shot('waist',[0,45,90],1.048,.39,420,500,'clothes',True,.104,.073)
shot('boots',[0,90,180,-90],.22,.52,430,520,'boots')
shot('pair',[0,45,180],.20,.45,440,500,'boots',True)

shot('neck',[0,135,180],1.46,.35,410,320,'clothes',True)
shot('opening',[-90,-45,180],1.088,.35,350,410,'clothes',True,-.1,0)
shot('ankle',[0,90,180],.075,.34,470,280,'boots',True,.095,0)
shot('rim',[0,90,180],.348,.23,350,280,'boots',True,.095,-.055)
hidden={'Study_Bag','Study_Flap','Study_Keeper0','Study_Keeper1','Study_Ring0','Study_Ring1'}
shot('under-mount',[45],1.116,.27,390,370,'clothes',True,.104,.073)
hidden.add('Study_Skirt')
hidden.add('Study_Mount')
shot('under-skirt',[0,90,180],1.073,.45,410,320,'clothes',True)

