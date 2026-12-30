"""Repair the winding of 320 pavement blocks opposite the bakery.

The top of each solid was facing out but the other ten triangles were
inside out. Keep the vertex order, world footprint and all original UVs.
The loose blades of grass in the third mesh are outside the block range.
"""
import bpy
import numpy as np

BASE = 'Grand-Rue • Chaussée | '
SOURCES = {'pierreD': 128, 'pave': 128, 'terreD': 64}
OLD = 'Before paving · '


def _corners(obj, count):
    mesh = obj.data
    assert obj.parent is None and not obj.modifiers
    faces = list(mesh.polygons)[:count*12]
    triangles = np.array([f.vertices[:] for f in faces]).reshape(count,12,3)
    ids = np.arange(count*8).reshape(count,8)
    assert np.array_equal(np.sort(triangles.reshape(count,36),axis=1)[:,[0,-1]],
                          ids[:,[0,-1]])
    points = np.array([v.co[:] for v in list(mesh.vertices)[:8*count]])
    p = points[triangles]
    u, v = p[:,:,1]-p[:,:,0], p[:,:,2]-p[:,:,0]
    d = p.mean(2)-points[ids].mean(1)[:,None,:]
    signed = np.sum(d*np.cross(u,v),axis=2)
    return faces, points, triangles, signed


def check():
    objects = bpy.context.scene.objects
    for material, count in SOURCES.items():
        name = BASE+material
        _, source, old, before = _corners(objects[OLD+name], count)
        faces, points, tri, after = _corners(objects[name], count)
        assert np.array_equal(source,points)
        assert np.array_equal(np.sort(old,axis=2),np.sort(tri,axis=2))
        assert np.all(before[:,:2]>0) and np.all(before[:,2:]<0)
        assert np.all(after>0) and not any(f.use_smooth for f in faces)
    print('Grand-Rue: verified', sum(SOURCES.values()), 'outward facing paving blocks')


def build(reserve):
    objects = bpy.context.scene.objects
    for material, count in SOURCES.items():
        obj = objects[BASE+material]
        old = obj.copy()
        old.name = OLD+obj.name
        reserve.objects.link(old)
        obj.data = obj.data.copy()
        faces, _, _, signed = _corners(obj, count)
        assert np.all(signed[:,:2]>0) and np.all(signed[:,2:]<0)
        for f, distance in zip(faces, signed.ravel(), strict=True):
            if distance < 0:
                f.flip()
            f.use_smooth = False
        obj.data.update()
    bpy.context.view_layer.update()
    check()
    return {BASE+k for k in SOURCES}
