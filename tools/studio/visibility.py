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
for view in sorted(cams):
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
