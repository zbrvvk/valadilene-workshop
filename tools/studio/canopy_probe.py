import bpy
import math
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from collections import Counter
s=bpy.context.scene
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
dg=bpy.context.evaluated_depsgraph_get()
def ray(k,x,y):
    c=cams[k]
    tr, br, bl, tl = c.data.view_frame(scene=s)
    loc=tl.lerp(tr,x/720).lerp(bl.lerp(br,x/720),y/540)
    eye = c.matrix_world.translation.copy()
    d=(c.matrix_world@loc-eye).normalized()
    for i in range(24):
        ok,v,n,idx,obj,mat=s.ray_cast(dg,eye,d,distance=c.data.clip_end)
        if not ok:break
        if obj.display_type!='WIRE' and not obj.hide_render and obj.visible_camera:
            return obj.name,idx,v
        eye=v+d*0.004
    return '',0,None
def fmt(v):
    return tuple(round(t,3) for t in v) if v is not None else None
for x,y in [(141,437),(139,330),(136,201),(135,151),(255,135),(350,75),(390,102),(503,146),(493,321),(497,447),(198,305),(537,340),(350,290),(472,311),(354,418),(358,154),(215,254),(296,373),(573,286)]:
    obj,idx,pt=ray('066',x,y)
    print('HITCH',x,y,obj,idx,fmt(pt))
    if pt is None:continue
    for k in ('065','067'):
        u,v,w=world_to_camera_view(s,cams[k],pt)
        first,ix,hit=ray(k,u*720,(1-v)*540)
        print('PROJ',k,x,y,round(u*800,1),round((1-v)*600,1),first,fmt(hit),round((hit-pt).length,3) if hit else '')
for k in ('065','066','067'):
    counts=Counter()
    for i in range(80):
        for j in range(60):
            obj,idx,pt=ray(k,i*9+4.5,j*9+4.5)
            if pt and -46<pt.x<-38 and 26<pt.y<33 and 0.1<pt.z<5.4:
                counts[obj]+=1
    print('SAMPLE',k,counts.most_common(24))
for s in bpy.data.scenes:
    if s.name[:2] in ('02','03'):
        print('STREET',s.name,len(s.objects))
        print('STREET',[(o.name,len(o.data.vertices)) for o in s.objects if o.type=='MESH'])
