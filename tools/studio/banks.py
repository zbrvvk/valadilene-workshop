import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
def obj(name):
    return s.objects['Pont • '+name]
def points(n):
    o=obj(n)
    return np.array([o.matrix_world@v.co for v in o.data.vertices])
def shape(n):
    p=points(n)
    f=np.array([v.vertices[:] for v in obj(n).data.polygons])
    print("BASIC",n,sum(x.use_smooth for x in obj(n).data.polygons),len(f), 'MOD', [m.name for m in obj(n).modifiers], 'VERT',p[:8].round(5).tolist(), 'TRI', f[:4].tolist())
for ob in s.objects:
    if 'pont et berges' in ob.name.lower() and ob.type=='MESH':
        p=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
        print('LEGACY',ob.name,ob.data.name,len(p),len(ob.data.polygons),ob.hide_render,ob.visible_camera,ob.display_type,[m.name for m in ob.data.materials if m],p.min(0).round(2).tolist(),p.max(0).round(2).tolist())
        if len(ob.data.polygons)>900:
            for idx in [228,509,556,720,721,886]:
                f=ob.data.polygons[idx]
                print('FACE',ob.name,idx,ob.data.materials[f.material_index].name, f.use_smooth, p[list(f.vertices)].round(3).tolist())
o=obj('rive nord | bordPont')
p=points('rive nord | bordPont')
for idx in [1629,1781,1890,2037,2157,1804,2258,2707,3045]:
    f=o.data.polygons[idx]
    print('FACE',idx,p[list(f.vertices)].round(3).tolist())
for ob in s.objects:
    if ob.type=='MESH' and 'eau courante' in ob.name:
        p=np.array([ob.matrix_world@v.co for v in ob.data.vertices])
        print('WATER',ob.name,p.min(0).round(3).tolist(),p.max(0).round(3).tolist())
dg=bpy.context.evaluated_depsgraph_get()
cam=s.objects.get(next(o.name for o in s.objects if o.type=='CAMERA' and o.name.startswith('102')))
frame=np.array(cam.data.view_frame(scene=s))
lo,hi=frame.min(axis=0),frame.max(axis=0)
for y in [183,203,220,231,247,264,282]:
    row=[]
    for x in range(670,800,15):
        eye=cam.matrix_world.translation.copy()
        ray=(cam.matrix_world@Vector((lo[0]+(hi[0]-lo[0])*x/800,hi[1]-(hi[1]-lo[1])*y/600,lo[2]))-eye).normalized()
        for count in range(6):
            ok,pos,normal,face,o,_=s.ray_cast(dg,eye,ray,distance=cam.data.clip_end)
            if not ok:break
            if o.display_type=='WIRE' or not o.visible_camera or o.hide_render:
                eye=pos+ray*.003
                continue
            row.append(o.name+' '+str(face)+' '+str(np.round(pos,2)))
            break
    print('SAW',y,row)
