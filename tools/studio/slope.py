import bpy,numpy as np
from mathutils import Vector
s=bpy.context.scene
BANK = ('schiste', 'roche humide', 'lit de rivière', 'pin 1', 'gneiss', 'granit',
        'tourbe', 'pâturages', 'bruyère', 'pierre de taille')



points=[]
for label in BANK:
    obj = s.objects['Relief • pont et berges | ' + label]
    coords=np.array([obj.matrix_world @ v.co for v in obj.data.vertices])
    faces=np.array([list(f.vertices) for f in obj.data.polygons])
    points.append(coords[faces])
p=np.concatenate(points,0)
def normals(p):
    vec = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    return vec/np.maximum(np.linalg.norm(vec,axis=1)[:,None],1e-12)
def w(value,lo,hi):
    t = np.clip((value-lo)/(hi-lo),0,1)
    return t*t*(3-2*t)
x,y,z=p.transpose(2,0,1)
for left in (27.57,27.50,27.4,27.28):
    for power in (.9,.84,.77,.68,.60,.54):
        for floor in (-3.7,-4.2,-4.9):
            along=w(y,-5.3,-4.65)*w(y,10.36,9.55)
            drop=w(z,floor,-3.40)*w(z,-.02,-.70)
            offset=power*np.maximum(0,x-left)*w(x,29.5,28.30)*along*drop
            u=p.copy()
            u[:,:,0]-=np.where(offset>.00005,offset,0)
            changed=np.max(offset,axis=1)>.00005
            dots=(normals(p[changed])*normals(u[changed])).sum(1)
            visible=(x>=27.686)&(x<=28.31)&(y>-4.65)&(y<9.55)&(z>-3.39)&(z<-.7)
            print('GRID',left,power,floor,'min',round(dots.min(),4),'flip',int((dots<.001).sum()),'outliers',int((u[:,:,0][visible]>27.68).sum()),'max x',round(u[:,:,0][visible].max(),4),'shift',round(offset.max(),3))
