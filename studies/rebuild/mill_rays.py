"""Check a proposed identification of the mill roof boss from two angles.

Run in Blender with CII or later open. Inputs are estimates on an 800x600
raster. The closest points on the two rays generally do not coincide.
The midpoint is a diagnostic for a translation, not a recovered position.
"""
from itertools import product
import bpy
import numpy as np
from mathutils import Vector


def ray(camera, scene, pixel):
    tr, _, bl, tl = camera.data.view_frame(scene=scene)
    x,y = map(float,pixel)
    d = tl + (x/800)*(tr-tl) + (y/600)*(bl-tl)
    return np.array(camera.matrix_basis.translation), np.array(
        (camera.matrix_basis.to_3x3()@d).normalized())


def meet(first, second):
    a,u = first
    b,v = second
    basis = np.column_stack((u,-v))
    t,_,rank,_ = np.linalg.lstsq(basis,b-a,rcond=None)
    if rank != 2 or min(t)<=0:
        raise ValueError('Need two non-parallel forward rays')
    p,q = a+t[0]*u, b+t[1]*v
    return (p+q)/2, np.linalg.norm(p-q)


def project(camera, scene, xyz):
    tr, _, bl, tl = camera.data.view_frame(scene=scene)
    p = camera.matrix_basis.inverted()@Vector(xyz)
    assert p.z < 0.
    p *= tl.z/p.z
    return (800*(p.x-tl.x)/(tr.x-tl.x),600*(p.y-tl.y)/(bl.y-tl.y))


def report():
    s = next(s for s in bpy.data.scenes if s.name.startswith('01 '))
    cameras = []
    for number in ('067','173'):
        c, = [o for o in s.objects if o.type=='CAMERA' and o.name.startswith(number+' ·')]
        assert c.parent is None and c.data.type == 'PERSP'
        cameras.append(c)
    boss = s.objects['Manufacture • tour des eaux | cuivreV']
    point = np.mean([boss.matrix_basis@v.co for v in boss.data.vertices],axis=0)
    pc = np.array([[132,89],[608,105]])
    compare(s,cameras,s,pc,point)
    if s.get('street_scale'):
        street = next(k for k in bpy.data.scenes if k.name.startswith('08 '))
        road = street.objects['Street · Road to the canal']
        compare(s,[cameras[0],road],street,pc,point)


def compare(s,cameras,second,pc,point):
    views = [s,second]
    for cam,pixel,view in zip(cameras,pc,views):
        print(cam.name,'model',np.round(project(cam,view,point),1),'PC estimate',pixel)
    offsets = []
    for perturb in product([0,-5,5],repeat=4):
        pixels = pc+np.array(perturb).reshape(2,2)
        q,gap = meet(*(ray(cam,view,xy) for cam,xy,view in zip(cameras,pixels,views)))
        offsets.append(q-point)
        if len(offsets)==1:
            print('Gap (m)', round(gap,3), 'midpoint minus model (m)', np.round(q-point,3))
    print('Range over 81 samples (m)',
          np.min(offsets,axis=0).round(3),np.max(offsets,axis=0).round(3))
    distances = np.linalg.norm(offsets,axis=1)
    print('Distances to midpoint (m)',round(min(distances),2),round(max(distances),2))


if __name__ == '__main__':
    report()
