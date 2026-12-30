"""Measure the 072 path edge, surfaces and adjacent kerbs."""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=bpy.context.scene
bpy.context.view_layer.update()
c=next(o for o in s.objects if o.name.startswith('072 ') and o.type=='CAMERA')
def coords(v):
    x,y,z=world_to_camera_view(s,c,v)
    return (round(800*x),round(600*(1-y)))
for o in s.objects:
    if o.type!='MESH':continue
    if not (o.name in ('Sol.006','Allée.015','Allée.016','Allée.017','Allée.018','Allée.019') or o.name.startswith(('Parvis • allées |','Parvis • perron |','072 · Облицовка'))):continue
    print('MESH',o.name,len(o.data.vertices),len(o.data.polygons),o.data.users,[(m.type,getattr(m,'width',0)) for m in o.modifiers])
    vs=[o.matrix_world@v.co for v in o.data.vertices]
    def fmt(v):return tuple(round(q,4) for q in v)
    for i in range(0,len(vs)-7,8):
        pts=vs[i:i+8]
        mn,mx=(Vector(fn(row) for row in zip(*pts)) for fn in (min,max))
        if (mx.z>0.4 or i%40==0 or len(vs)<=32 or mx.y<46):
            print('SEG',o.name,i,fmt(mn),fmt(mx),coords(mn),coords(mx))
    if o.name.endswith('allées | roadS'):
        for i,v in enumerate(vs):
            print('PT',i,fmt(v),coords(v))
        for p in o.data.polygons:print('FAC',p.index,tuple(p.vertices),fmt(p.normal))
print('SURVEY OK')
