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
for view in ['109','110','079','169','072','067']:
    cam=cams[view]
    for x in (0.15,0.5,0.86):
        for y in (0.18,0.5,0.85):
            rays(cam,x,y,6 if view=='109' else 1)
for x,y in [(0.8,0.805),(0.81,0.79),(0.82,0.74),(0.824,0.70),(0.825,0.60),(0.82,0.54),(0.805,0.815),(0.69,0.805)]:
    rays(cams['079'],x,y,3)
for x,y in [(0.340,0.861),(0.340,0.884),(0.345,0.844),(0.4,0.863),(0.318,0.872),(0.3,0.886)]:
    rays(cams['072'],x,y,3)
for x,y in [(0.371,0.352),(0.4,0.32),(0.414,0.36),(0.416,0.40),(0.28,0.301)]:
    rays(cams['067'],x,y,3)
for o in s.objects:
    if o.type not in ('MESH','CURVE','FONT'):
        continue
    pts=[o.matrix_world@Vector(v) for v in o.bound_box]
    lo=Vector(tuple(map(min,zip(*pts))))
    hi=Vector(tuple(map(max,zip(*pts))))
    if any(w in o.name.lower() for w in ('grue','potence','palán','palier','palan','barrage','vanne','digue','treuil','ecluse','écluse','h8 203','h8 204','vestibule • comptoir','voiture •','salon •','guichet •','réception •','comptoir','clochette','tasse','groom')):
        print('OBJ',o.name,vec(lo),vec(hi),o.hide_render,len(o.data.vertices) if o.type=='MESH' else 0)
