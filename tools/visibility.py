"""Identify the surface under a sample grid in each town camera, in the unscaled camera frame."""
import bpy
from mathutils import Vector

s=next(x for x in bpy.data.scenes if x.name.startswith('01 '))
bpy.context.window.scene=s
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
dg=bpy.context.evaluated_depsgraph_get()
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
