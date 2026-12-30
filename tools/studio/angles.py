import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
d=bpy.context.evaluated_depsgraph_get()
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
def box(vs):
    return [tuple(round(fn(a),3) for a in zip(*vs)) for fn in (min,max)]
for o in s.objects:
    if o.type!='MESH' or o.hide_render or not o.visible_camera or o.display_type=='WIRE':continue
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]
    lo,hi=box(pts)
    if lo[0]>28 or hi[0]<10 or lo[1]>99 or hi[1]<67 or lo[2]>5:continue
    if hi[1]-lo[1]>36 or hi[0]-lo[0]>32:continue
    print('GROUP',o.name,lo,hi,len(o.data.vertices))
for key in ('155','176','187','101','102'):
    c=cams[key]
    vs=c.data.view_frame(scene=s)
    minx,miny,z=[min(r) for r in zip(*vs)]
    maxx,maxy,_=[max(r) for r in zip(*vs)]
    seen={}
    def probe(x,y):
        loc=Vector((minx+(maxx-minx)*(x/800),maxy-(maxy-miny)*(y/600),z))
        origin=c.matrix_world.translation.copy()
        ray=(c.matrix_world@loc-origin).normalized()
        for i in range(8):
            ok,v,n,idx,obj,mat=s.ray_cast(d,origin,ray,distance=c.data.clip_end)
            if not ok:return
            if obj.display_type=='WIRE' or not obj.visible_camera or obj.hide_render:
                origin=v+ray*0.003
                continue
            seen.setdefault(obj.name,[]).append((x,y,*v))
            break
    for y in range(7,600,14):
        for x in range(7,800,14):
            probe(x,y)
    for name,l in sorted(seen.items(),key=lambda x:-len(x[1])):
        print('SEEN',key,len(l),name,box(l))
