import bpy
import numpy as np
from mathutils import Vector
s=bpy.context.scene
objects=[o for o in s.objects if o.type=='MESH' and (o.name.startswith('Pont •') or 'pontr' in o.name.lower())]
for o in sorted(objects,key=lambda x:x.name):
    bounds=np.array([list(o.matrix_world@Vector(v)) for v in o.bound_box])
    print('MESH', o.name,len(o.data.vertices),len(o.data.polygons),'/'.join(x.name if x else '-' for x in o.data.materials)[:92],np.round(np.array([bounds.min(0),bounds.max(0)]).flatten(),3).tolist())
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
graph=bpy.context.evaluated_depsgraph_get()
from collections import Counter
def surfaces(n):
    cam=cams[n]
    lo,hi=np.array(cam.data.view_frame(scene=s)).min(axis=0),np.array(cam.data.view_frame(scene=s)).max(axis=0)
    hits=Counter()
    for y in range(5,600,10):
        for x in range(5,800,10):
            eye=cam.matrix_world.translation.copy()
            ray=(cam.matrix_world@Vector((lo[0]+(hi[0]-lo[0])*x/800,hi[1]-(hi[1]-lo[1])*y/600,lo[2]))-eye).normalized()
            for j in range(10):
                ok,pos,normal,face,obj,matrix=s.ray_cast(graph,eye,ray,distance=cam.data.clip_end)
                if not ok:break
                if obj.display_type=='WIRE' or not obj.visible_camera or obj.hide_render:
                    eye=pos+ray*.003
                    continue
                hits[obj.name]+=1
                break
    print('SURF',n,hits.most_common(12))
    print('PONT',n,[(k,c) for k,c in hits.most_common() if k.startswith('Pont •')])
for key in ('101','102','173','087','179','155','187'):
    surfaces(key)
