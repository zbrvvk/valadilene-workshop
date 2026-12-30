import bpy
import math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from collections import Counter
for s in bpy.data.scenes:
    if s.name[:2] not in ('02','03'): continue
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    assert s.camera.parent==None
    s.camera.matrix_world=s.camera.matrix_basis.copy()
    print('DOUBLE',s.name[:2],s.camera.matrix_world.translation[:])
    for t in s.objects:
        if t.type=='MESH' and t.parent==None:
            t.matrix_world=t.matrix_basis.copy()
    bpy.context.view_layer.update()
    print('CORNER',s.name,s.world.name,s.view_settings.look,s.view_settings.exposure,[(n.type,n.name) for n in s.node_tree.nodes] if s.node_tree else [])
    c=s.camera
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
        if ok:
            mesh=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            tag=mesh.materials[mesh.polygons[idx].material_index].name if 0<=idx<len(mesh.polygons) else 'unknown'
            print('SURF',k,x,y,obj.name,tag,idx,fmt(v),fmt(n))
    mats=set()
    for o in s.objects:
        if o.type=='LIGHT':print('LAMP',o.name,o.data.type,o.data.energy,fmt(o.rotation_euler),fmt(o.data.color))
        if o.type!='MESH':continue
        keys=Counter(p.material_index for p in o.data.polygons)
        print('LOCAL',o.name, bbox([o.matrix_world@Vector(p) for p in o.bound_box]),[(o.data.materials[idx].name,n) for idx,n in keys.items()][:26],o.data.users)
        mats.update(o.data.materials)
        if o.name.startswith(('146.04 ','145.06 ','146.07 ')):
            print("MOD",o.name,[(q.name,q.type) for q in o.modifiers])
            for i,p in enumerate(o.data.polygons):
                tag=o.data.materials[p.material_index].name
                coords=[o.matrix_world@o.data.vertices[j].co for j in p.vertices]
                border=bbox([proj(pt) for pt in coords])
                if tag=='brick.001' and (i%7==0 or len(coords)>5 or i<7):
                    print('SIDE',i,len(coords),border,bbox(coords))
                if tag in ('rose','door.001') and len(coords)>5:print('GLAZE',i,tag,border,bbox(coords))
                if o.name.startswith('145.06 ') and tag in ('pave','kerb','rim','stone','limestone') and border[0][0]<340 and border[1][0]>170 and border[1][1]>450 and border[0][1]<500:
                    print('MASON',tag,border,bbox(coords))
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

print('CORNERS CHECKED')
