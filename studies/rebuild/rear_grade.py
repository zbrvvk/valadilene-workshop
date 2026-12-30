"""Clear the rear lawn and the existing 183 camera from the low ridge.

Use after district placement and tree registration. The original fir crown
has no remaining trunk here. Keep the removed triangles and the previous
ridge, as well as the buried spur and its two exposed kerbs, in reserve.
"""
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from turn import LAWN, _coords, _faces

RIDGE = 'Crête 1'
STEMS = 'Relief • lisières | branches'
PINES = 'Relief • lisières | pin '
SPUR = ('Allée.012', 'Bordure.024', 'Bordure.025')
PRIOR = 'Prior 183 · '


def _save(obj,reserve):
    if obj.parent or obj.modifiers or obj.data.shape_keys or PRIOR+obj.name in bpy.data.objects:
        raise ValueError('Expected original landscape mesh ' + obj.name)
    old = obj.copy()
    old.name = PRIOR+obj.name
    reserve.objects.link(old)
    obj.data = obj.data.copy()


def _orphan(obj):
    triangles = _coords(obj)[_faces(obj)]
    tip = triangles[np.arange(len(triangles)),triangles[:,:,2].argmax(1)]
    return np.linalg.norm(tip[:,:2]-[-77,-76],axis=1)<1


def _cut(obj, count):
    mask = _orphan(obj)
    assert mask.sum()==count
    faces = _faces(obj)
    ids = np.unique(faces[mask])
    if len(ids)!=3*count or np.isin(faces[~mask],ids).any():
        raise ValueError('Crown fragments are connected to other faces')
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in ids],context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def _profile(p):
    # Keep the XY triangulation and summit. Blend the foot of the slope
    # back into the old grades on either side of the garden.
    def smooth(t):
        u = np.clip(t,0,1)
        return u*u*(3-2*u)
    x,y,z = p.T
    weight = smooth((x+99)/9)*smooth((-x-54)/7)*smooth((-70-y)/5)
    limit = -.70+1.95*np.maximum(0,-87.60-y)
    drop = weight*np.maximum(z-limit,0)
    return z-np.where(drop>.001,drop,0)


def _maximum(obj,lo,hi):
    # Clip the actual ridge triangles to the footprint. The maximum of
    # each resulting planar polygon occurs at one of its vertices.
    tri = _coords(obj)[_faces(obj)]
    xy = tri[:,:,:2]
    tri = tri[(xy.min(1)<=hi).all(1)&(xy.max(1)>=lo).all(1)]
    height = -np.inf
    for raw in tri:
        p = list(raw)
        for axis in (0,1):
            for sign,bound in ((1,lo[axis]),(-1,hi[axis])):
                out = []
                for a,b in zip(p,p[1:]+p[:1]):
                    i = (a[axis]-bound)*sign>=0
                    j = (b[axis]-bound)*sign>=0
                    if i:
                        out.append(a)
                    if i != j:
                        out.append(a+(b-a)*((bound-a[axis])/(b[axis]-a[axis])))
                p = out
        if p:
            height = max(height,max(v[2] for v in p))
    assert np.isfinite(height)
    return height


def check():
    objects = bpy.context.scene.objects
    lawn = _coords(objects[LAWN])
    lo,hi = lawn[:,:2].min(0),lawn[:,:2].max(0)
    for name in SPUR:
        obj = bpy.data.objects[name]
        assert len(obj.users_collection)==1 and obj.users_collection[0].hide_render
        assert obj.users_collection[0].hide_viewport
        p = _coords(obj)
        assert (p[:,:2]>lo).all() and (p[:,:2]<hi).all()
        if name==SPUR[0]:
            assert .0004 < lawn[:,2].max()-p[:,2].max() < .0006
    stems = _coords(objects[STEMS])[:724*8].reshape(-1,8,3)
    distance = np.linalg.norm(stems[:,:4,:2].mean(1)-[-77,-76],axis=1).min()
    assert distance > 22
    for j,n in enumerate((3,5,22)):
        obj = objects[PINES+str(j)]
        old = objects[PRIOR+obj.name]
        mask = _orphan(old)
        assert mask.sum()==n and not _orphan(obj).any()
        expected = np.delete(_coords(old),np.unique(_faces(old)[mask]),axis=0)
        assert np.max(np.abs(expected-_coords(obj)))<.00001
    obj = objects[RIDGE]
    old = objects[PRIOR+RIDGE]
    source = _coords(old)
    p = _coords(obj)
    assert np.array_equal(_faces(old),_faces(obj))
    assert np.max(np.abs(p[:,:2]-source[:,:2]))<.00002
    assert np.max(np.abs(p[:,2]-_profile(source)))<.00002
    assert (source[:,2]-p[:,2]>.001).sum()==119
    peak = _maximum(obj,lo,hi)
    assert peak < -.10
    camera = objects['183 · Боковой сад усадьбы'].matrix_basis.translation
    a = np.array(camera[:2])-.01
    b = a+.02
    was,now = (_maximum(k,a,b) for k in (old,obj))
    assert was>camera.z+2 and now<camera.z-4
    print('Rear lawn: highest ridge point (m)',round(peak,3),
          'camera site old/new (m)',round(was,3),round(now,3))


def build(reserve):
    objects = bpy.context.scene.objects
    for name in SPUR:
        obj = objects[name]
        for collection in list(obj.users_collection):
            collection.objects.unlink(obj)
        reserve.objects.link(obj)
    changed = {RIDGE,*SPUR}
    for j,n in enumerate((3,5,22)):
        obj = objects[PINES+str(j)]
        _save(obj,reserve)
        _cut(obj,n)
        changed.add(obj.name)
    obj = objects[RIDGE]
    _save(obj,reserve)
    p = _coords(obj)
    target = _profile(p)
    inv = obj.matrix_basis.inverted()
    for i in np.flatnonzero(target!=p[:,2]):
        obj.data.vertices[int(i)].co = inv @ Vector((*p[i,:2],target[i]))
    obj.data.update()
    bpy.context.view_layer.update()
    check()
    return changed
