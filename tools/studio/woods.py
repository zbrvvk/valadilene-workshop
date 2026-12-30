"""Identify the surface under selected v84 pixels, in the unscaled camera frame."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

s=bpy.context.scene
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
        print('HIT',cam.name[:3],round(x,3),round(y,3),obj.name,vec(pt),vec(normal),[m.name for m in obj.data.materials if m][:4],round((pt-start).length,3))
        p=pt+direction.normalized()*0.008

for view in ['090','109','110','149','150']:
    for x,y in [(0.28,0.5),(0.54,0.65),(0.84,0.32),(0.70,0.55),(0.68,0.81),(0.87,0.69),(0.13,0.42),(0.09,0.84),(0.53,0.32),(0.34,0.13)]:
        rays(cams[view],x,y)
for c in bpy.data.collections:
    if c.name.startswith(('28 · Barrage','21 · Bois','XLIV · Поворот')):
        for o in c.objects:
            if o.type=='MESH' and o.visible_get() and not o.hide_render:
                pts=[o.matrix_world@Vector(p) for p in o.bound_box]
                print("DAM",o.name, vec(map(min,zip(*pts))),vec(map(max,zip(*pts))),[m.name for m in o.data.materials if m],len(o.data.vertices))
