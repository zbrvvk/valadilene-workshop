from mathutils.bvhtree import BVHTree
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import bpy
from collections import Counter
def audit(s):
    if s.camera.name[:3]!='146':return
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    s.camera.matrix_world=s.camera.matrix_basis.copy()
    o=next(a for a in s.objects if a.name.startswith('146.04 '))
    d=o.data
    world=o.matrix_basis.copy()
    vs=[world@v.co for v in d.vertices]
    wall=BVHTree.FromPolygons(vs,[p.vertices[:] for p in d.polygons if p.material_index==0 and p.index<144])
    eye=s.camera.matrix_world.translation
    def px(v):
        u,w,t=world_to_camera_view(s,s.camera,v)
        return (round(u*800,2),round((1-w)*600,2),round(t,3))
    def distance(v):
        hit,_,_,dist=wall.ray_cast(eye,(v-eye).normalized(),40)
        return round(dist-(v-eye).length,4) if hit else None
    def pr(i):
        p=d.polygons[i]
        a=[vs[k] for k in p.vertices]
        tang=[px(v) for v in a]
        u,v,t=zip(*tang)
        dif=[distance(x) for x in a]
        dif=[k for k in dif if k!=None]
        print('BOUND',i,d.materials[p.material_index].name,len(a),(min(u),min(v)),(max(u),max(v)),(min(t),max(t)),(min(dif),max(dif)) if dif else '-')
    tag=None
    for p in d.polygons:
        if p.material_index!=tag or p.index in [232,233,238,245,275,343,514,563,564,565,895,896,897,898] or 477<=p.index<=518 or 809<=p.index<=850:
            pr(p.index)
        tag=p.material_index
    for i in [232,233,564,565,896,897]:
        print('GLASS',i,[(px(vs[k]),distance(vs[k])) for k in d.polygons[i].vertices][::3])
    print('SHARED',len(set(i for p in list(d.polygons)[232:896] for i in p.vertices)&set(i for p in (list(d.polygons)[:232]+list(d.polygons)[896:]) for i in p.vertices)))
    print('FUNCTION',d.users,[(m.name,m.type,round(m.width,4)) for m in o.modifiers])
