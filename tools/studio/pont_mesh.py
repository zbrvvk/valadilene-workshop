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
for n in ('voûte | voiePont','voûte | rivePont','voûte | bordPont','voûte | pavéPont','canal | voiePont','canal | bordPont','rive nord | bordPont','chaussée | pavéPont','trottoir courbe | pavéPont','escalier | schistePont','escalier | bordPont'):
    shape(n)
    if n=='voûte | rivePont':
        a=points(n).reshape(-1,8,3)
        print('CELLS',a.min(axis=1).round(3).tolist()[:2],a.min(axis=1).round(3).tolist()[-2:])
deck=points('voûte | voiePont')[::4]
deck=np.vstack([deck,points('voûte | voiePont')[-3]])
for n in ('chaussée | mousse','chaussée | écorce','chaussée | rouillePont'):
    a=points(n)
    gap=a[:,2]-np.interp(a[:,0],deck[:,0],deck[:,2])
    print('GAPS',n,np.round(np.percentile(gap.reshape(-1,3).min(axis=1)*1000,[0,50,100]),3).tolist(),(gap.reshape(-1,3).min(axis=1)>.001).sum(),len(gap)//3)
v=points('réverbères | fonte')
for i in [True,False]:
    for j in [True,False]:
        a=v[(v[:,2]<.016)&((v[:,0]<34)==i)&((v[:,1]<-8.19)==j)]
        if len(a):print('BASIS',len(a),np.round(a.mean(axis=0),4).tolist(),np.round(np.ptp(a,axis=0),4).tolist())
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
            row.append(o.name[7:24]+' '+str(face))
            break
    print('SAW',y,row)
