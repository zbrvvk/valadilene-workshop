"""Identify the surface under selected v84 pixels, in the unscaled camera frame."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

s=max(bpy.data.scenes,key=lambda x:len(x.objects))
bpy.context.window.scene=s
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
dg=bpy.context.evaluated_depsgraph_get()
def vec(p):
    return [round(x,4) for x in p]
def rays(cam,x,y,depth=1):
    corners=cam.data.view_frame(scene=s)
    xx=[c.x for c in corners]
    yy=[c.y for c in corners]
    start=cam.matrix_world.translation
    line=Vector((min(xx)+(max(xx)-min(xx))*x,max(yy)-(max(yy)-min(yy))*y,corners[0].z))
    direction=cam.matrix_world.to_quaternion()@(line/abs(line.z))
    p=start+direction*cam.data.clip_start
    for _ in range(depth):
        hit,pt,normal,face,obj,m=s.ray_cast(dg,p,direction,distance=cam.data.clip_end)
        if not hit:
            break
        print('HIT',cam.name[:3],round(x,3),round(y,3),obj.name,vec(pt),vec(normal),round((pt-start).length,3))
        p=pt+direction.normalized()*0.008
for o in s.objects:
    if 'pont roulant' not in o.name.lower():
        continue
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]
    verts=[o.matrix_world@v.co for v in o.data.vertices]
    print('CRANE',o.name,len(verts),vec(map(min,zip(*verts))),vec(map(max,zip(*verts))))
    low=min(p.z for p in verts)
    base=[v for v in verts if v.z<low+0.00005]
    if low>0.3:
        continue
    print('BASE',o.name,len(base),vec(map(min,zip(*base))),vec(map(max,zip(*base))))
    for view in ['079','169']:
        pts=[world_to_camera_view(s,cams[view],v) for v in base]
        print('PROJECT',view,vec(map(min,zip(*pts))),vec(map(max,zip(*pts))))
    for p in base[::max(1,len(base)//8)][:10]:
        print('FOOT',vec(p))
for view in ['109','110','179','087','089','101','072','067']:
    cam=cams[view]
    hit=0
    for i in range(25):
        for j in range(19):
            corners=cam.data.view_frame(scene=s)
            xx=[c.x for c in corners]
            yy=[c.y for c in corners]
            line=Vector((min(xx)+(max(xx)-min(xx))*i/24,max(yy)-(max(yy)-min(yy))*j/18,corners[0].z))
            d=cam.matrix_world.to_quaternion()@(line/abs(line.z))
            p=cam.matrix_world.translation+d*cam.data.clip_start
            result=s.ray_cast(dg,p,d,distance=cam.data.clip_end)
            if result[0] and result[4].name.startswith('179 · Гребень'):
                hit+=1
    print('RIDGE_HITS',view,hit,475)
