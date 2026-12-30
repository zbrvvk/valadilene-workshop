import bpy
import numpy as np
from mathutils import Vector
s=bpy.context.scene
for o in s.objects:
    if o.type!='MESH' or not o.visible_get() or o.hide_render:
        continue
    xyz=np.array([o.matrix_world@Vector(p) for p in o.bound_box])
    lo=xyz.min(axis=0)
    hi=xyz.max(axis=0)
    if np.all(hi>[-40,19,0.12]) and np.all(lo<[-20,30,6.1]) and 'Ель' not in o.name:
        print('CANOPY',o.name,lo.round(3).tolist(),hi.round(3).tolist(),len(o.data.vertices))
    if (np.all(hi>[12,64,2]) and np.all(lo<[21,108,5.1]) and ('ступен' in o.name.lower() or 'escalier' in o.name.lower() or 'march' in o.name.lower() or 'тетив' in o.name.lower())):
        print('STAIR',o.name,lo.round(3).tolist(),hi.round(3).tolist(),len(o.data.vertices))
