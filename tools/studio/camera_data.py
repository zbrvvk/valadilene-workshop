"""Measure the 4:3 camera frames of the unmodified public Blender file."""
import bpy
import json
from mathutils import Vector

def vec(v):
    return [round(float(q),6) for q in v]

def describe(scene, obj):
    d=obj.data
    assert obj.parent is None and not obj.constraints and not obj.animation_data
    # In background mode an inactive scene may still have the identity world matrix.
    # These are static unparented objects. The basis includes delta transforms.
    transform = obj.matrix_basis.copy()
    basis = transform.to_quaternion()
    assert (transform.translation-obj.location).length < 0.00001
    print('MATRIX_CHECK',obj.name[:3],tuple(transform.translation),tuple(obj.matrix_world.translation))
    frame=d.view_frame(scene=scene)
    target=sum(frame,Vector())/4.0
    return dict(scene=scene.name[:2],object=obj.name,
                location_m=vec(transform.translation),
                center_ray=vec((basis@target).normalized()),
                lens_mm=round(d.lens,6),type=d.type,
                clip_m=[round(d.clip_start,5),round(d.clip_end,5)],
                shift=[round(d.shift_x,6),round(d.shift_y,6)],
                frame_rays=[vec((basis@v).normalized()) for v in frame])

def measure():
    views={}
    for scene in sorted(bpy.data.scenes,key=lambda x:x.name):
        bpy.context.window.scene=scene
        scene.frame_set(scene.frame_current)
        bpy.context.view_layer.update()
        for obj in scene.objects:
            if obj.type!='CAMERA' or (obj.name.startswith('179 ') != scene.name.startswith('04 ')):
                continue
            key=obj.name[:3]
            assert key not in views and key.isdigit()
            views[key]=describe(scene,obj)
    assert len(views)==60
    return dict(sorted(views.items()))

if __name__=='__main__':
    for key,view in measure().items():
        print('CAMERA_DATA',key,json.dumps(view,sort_keys=True,ensure_ascii=False))


import bpy
import math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter
for s in bpy.data.scenes:
    if s.name[:2] not in ('02','03'): continue
    bpy.context.window.scene=s
    s.frame_set(s.frame_current)
    bpy.context.view_layer.update()
    print('CORNER',s.name,s.world.name,s.view_settings.look,s.view_settings.exposure,[(n.type,n.name) for n in s.node_tree.nodes] if s.node_tree else [])
    c=s.camera
    print('ACTIVE',bpy.context.scene.name,tuple(c.matrix_world.translation),tuple(c.matrix_basis.translation))
    print('CAM',c.name,c.data.lens,c.data.shift_x,c.data.shift_y,tuple(c.location),tuple(c.rotation_euler))
    def fmt(p):return tuple(round(x,4) for x in p)
    def proj(pt):
        x,y,z=world_to_camera_view(s,c,pt)
        return (round(800*x,2),round(600*(1-y),2),round(z,3))
    def bbox(pts):
        return [fmt(fn(row) for row in zip(*pts)) for fn in (min,max)]
    def walk(k,x,y):
        tr, br, bl, tl = c.data.view_frame(scene=s)
        loc=tl.lerp(tr,x/800).lerp(bl.lerp(br,x/800),y/600)
        eye=c.matrix_world.translation.copy()
        d=(c.matrix_world@loc-eye).normalized()
        ok,v,n,idx,obj,mat=s.ray_cast(bpy.context.evaluated_depsgraph_get(),eye,d,distance=c.data.clip_end)
        if ok:print('SURF',k,x,y,obj.name,obj.data.materials[obj.data.polygons[idx].material_index].name,idx,fmt(v),fmt(n))
    mats=set()
    for o in s.objects:
        if o.type=='LIGHT':print('LAMP',o.name,o.data.type,o.data.energy,fmt(o.rotation_euler),fmt(o.data.color))
        if o.type!='MESH':continue
        keys=Counter(p.material_index for p in o.data.polygons)
        print('LOCAL',o.name, bbox([o.matrix_world@Vector(p) for p in o.bound_box]),[(o.data.materials[idx].name,n) for idx,n in keys.items()][:26],o.data.users)
        mats.update(o.data.materials)
        if o.name.startswith(('146.04 ','146.05 ','146.14 ','146.15 ','146.16 ','145.06 ','145.06b ')):
            for idx,n in keys.items():
                vertices={i for p in o.data.polygons if p.material_index==idx for i in p.vertices}
                if len(vertices)>2000:vertices=list(vertices)[::5]
                print("SHAPE",o.name,o.data.materials[idx].name,n,bbox([proj(o.matrix_world@o.data.vertices[i].co) for i in vertices]))
    for m in sorted(mats, key=lambda a:a.name):
        if not m or not m.node_tree:continue
        print('SURFACE',m.name,m.users,[(n.type,[(q.name,q.is_linked,round(q.default_value,4)) for q in n.inputs if q.name in ('Roughness','Metallic','Strength','Distance')]) for n in m.node_tree.nodes if n.type in ('BSDF_PRINCIPLED','BUMP')])
    for xy in [(144,529),(483,483),(563,489),(650,431),(705,413),(483,372),(660,477),(690,320),(590,284),(496,279),(518,377),(470,253),(591,345),(466,350),(321,243),(134,222),(370,439),(700,550),(362,573),(374,387),(230,439),(187,469)]:
        walk(s.name[:2],*xy)
