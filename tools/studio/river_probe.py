"""Locate the visible bridge banks, station garden and opposing walls."""
from collections import Counter
import bpy
from mathutils import Vector
s=bpy.context.scene
s.frame_set(s.frame_current)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
for key in ('072','101','053'):
    c=cams[key]
    vs=c.data.view_frame(scene=s)
    minx,miny,z=[min(r) for r in zip(*vs)]
    maxx,maxy,_=[max(r) for r in zip(*vs)]
    seen=Counter()
    def probe(x,y):
        loc=Vector((minx+(maxx-minx)*(x/800),maxy-(maxy-miny)*(y/600),z))
        origin=c.matrix_world.translation.copy()
        ray=(c.matrix_world@loc-origin).normalized()
        for i in range(6):
            ok,v,n,idx,obj,mat=s.ray_cast(dg,origin,ray,distance=c.data.clip_end)
            if not ok:return
            if obj.display_type=='WIRE' or not obj.visible_camera:
                origin=v+ray*0.003
                continue
            mesh=obj.evaluated_get(dg).data
            tag=mesh.materials[mesh.polygons[idx].material_index].name if 0<=idx<len(mesh.polygons) and mesh.materials else '?'
            seen[obj.name,tag]+=1
            if seen[obj.name,tag]==1:
                pts=[obj.matrix_world@Vector(p) for p in obj.bound_box]
                bbox=[tuple(round(f(r),2) for r in zip(*pts)) for f in (min,max)]
                print('OBJECT',key,obj.name,'MAT',tag,'AT',x,y,len(obj.data.vertices),bbox,obj.data.users)
            break
    for y in range(35,600,26):
        for x in range(14,800,31):
            probe(x,y)
    for (name,tag),n in seen.most_common(45):
        print('DENSITY',key,n,name,tag)
    print('VIEW',key,len(seen))
