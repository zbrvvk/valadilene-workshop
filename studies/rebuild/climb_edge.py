"""Close the exposed shoulder seams in the church climb, including view 179.

Fit the existing banks to the placed roadbed. Their two meshes share one
material with rocks and grass, so select by topology before touching any
vertices. Street lamps, kerbstones and the pavement retain their poses.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from bridge import _islands
from slope import _coords, _faces, _write

SOIL = 'Beffroi • lacets | Lichen'
BED = 'East approach · roadbed'
FIR = 'Ель · 4570'


def _parts(obj):
    """Recover two 88 by 8 strips and separate the single-face grass blades."""
    p,t = _coords(obj),_faces(obj)
    assert len(t)==len(obj.data.polygons)
    strips = [np.asarray(ids) for ids in _islands(obj.data) if len(ids)==704]
    assert len(strips)==2
    strips.sort(key=lambda ids:-p[ids,1].mean())
    out = []
    for i,ids in enumerate(strips):
        rows = ids[np.argsort(p[ids,0])].reshape(88,8)
        assert np.ptp(p[rows,0],axis=1).max()<.15
        sign = 1-2*i
        inner = rows[np.arange(88),np.argmin(sign*p[rows,1],axis=1)]
        selected = np.isin(t[:,0],ids)
        assert selected.sum()==1218
        assert np.array_equal(selected,np.isin(t,ids).all(1))
        # Verify that the chosen points form an uninterrupted boundary.
        faces = t[selected]
        lines = np.column_stack((faces.ravel(),np.roll(faces,-1,axis=1).ravel()))
        edges,counts = np.unique(np.sort(lines,axis=1),axis=0,return_counts=True)
        outer = set(map(tuple,edges[counts==1]))
        assert len(outer)==188
        assert all(tuple(sorted(pair)) in outer for pair in zip(inner,inner[1:]))
        out.append((inner,rows[-1],selected,sign))
    loose = (np.bincount(t.ravel())[t]==1).all(1)
    blades = t[loose]
    assert blades.shape==(10026,3)
    return p,t,out,blades


def _up(p,tri):
    a,b,c = p[tri].transpose(1,0,2)
    return np.cross(b-a,c-a)[:,2]


def _surface(p,t,banks):
    keep = banks[0][2]|banks[1][2]
    return BVHTree.FromPolygons(p,t[keep],all_triangles=True)


def _seat(p, blades, grade):
    # Each unconnected triangle has two base vertices. Test both plus the
    # midpoint. The last few tufts beyond the bank belong on level ground.
    from approach import _sample_meshes
    level = _sample_meshes([bpy.context.scene.objects['Sol.004']])
    order = np.argsort(p[blades,2],axis=1)
    roots = p[np.take_along_axis(blades,order[:,:2],axis=1)]
    probes = np.concatenate((roots,roots.mean(1,keepdims=True)),axis=1)
    gaps = []
    for x,y,z in probes.reshape(-1,3):
        pos = (x,y,6.)
        hit = grade.ray_cast(pos,(0,0,-1),7.)[0]
        if hit is None:
            assert x>76.9, (x,y,z)
            hit = level.ray_cast(pos,(0,0,-1),7.)[0]
        assert hit is not None
        gaps.append(z-hit.z)
    return np.array(gaps).reshape(-1,3).max(1)


def _foot(objects, reserve):
    """Refit only the hidden foot of the fir. Keep the earlier 3 mm seat."""
    from approach import _sample_meshes
    tree = objects[FIR]
    p = _coords(tree)
    assert len(p)==81822
    height = p[9:18,2].min()-p[:9,2].max()
    assert abs(height-(.527 if reserve is None else .684))<.005
    soil = _sample_meshes([objects[SOIL]])
    samples = [p[:9].mean(0)]
    for a,b in zip(p[:9],np.roll(p[:9],-1,axis=0)):
        samples.extend(np.linspace(a,b,8,endpoint=False))
    gap = max(z-soil.ray_cast((x,y,z+1.),(0,0,-1),2.)[0].z for x,y,z in samples)
    if reserve is None:
        assert abs(gap+.003)<.0001, gap
        return
    assert -.18 < gap < -.14, gap
    old = tree.copy()
    old.name = 'Earlier climb · roadside fir'
    reserve.objects.link(old)
    new = p.copy()
    new[:9,2] -= gap+.003
    _write(tree,p,new)


def build(reserve):
    objects = bpy.context.scene.objects
    obj = objects[SOIL]
    original = obj.copy()
    original.name = 'Earlier climb · shoulders'
    reserve.objects.link(original)
    p,t,banks,blades = _parts(obj)
    bed = _coords(objects[BED]).reshape(88,4,3)
    new = p.copy()
    for i,(inner,cap,selected,sign) in enumerate(banks):
        rim = bed[:,i]
        gap = (p[inner,1]-rim[:,1])*sign
        assert .125 < gap.min() and gap.max() < .22
        # Extend the last course to the end of the climb. Seat the whole
        # inner edge just inside the solid roadbed below the kerbstones.
        new[cap,0] = rim[-1,0]
        new[inner] = rim + [0.,-.012*sign,-.006]
        assert (_up(new,t[selected])*sign>.15).all()
    grade = _surface(new,t,banks)
    clearance = _seat(new,blades,grade)
    move = clearance>-.004
    assert 0 < move.sum() < 500 and clearance.max()<.24
    new[blades[move],2] -= clearance[move,None]+.012
    _write(obj,p,new)
    # The right strip was facing down. Leave the adjoining rock and
    # vegetation normals intact. All faces in this mesh are triangles.
    for j in np.flatnonzero(banks[1][2]):
        obj.data.polygons[int(j)].flip()
    obj.data.update()
    bpy.context.view_layer.update()
    _foot(objects,reserve)
    bpy.context.view_layer.update()
    print('Climb shoulders: 176 edge points, 1218 corrected normals,',
          int(move.sum()),'grass blades seated')
    return {SOIL,FIR}


def check():
    objects = bpy.context.scene.objects
    _foot(objects,None)
    p,t,banks,blades = _parts(objects[SOIL])
    bed = _coords(objects[BED]).reshape(88,4,3)
    grade = _surface(p,t,banks)
    count = 0
    for i,(inner,cap,selected,sign) in enumerate(banks):
        assert (_up(p,t[selected])>.15).all()
        rim = bed[:,i]
        assert np.max(np.abs(p[inner]-rim-[0.,-.012*sign,-.006]))<.00005
        assert np.max(np.abs(p[cap,0]-rim[-1,0])) < .00005
        # Look at the actual sloping sheets between successive courses.
        # Exclude the kerbs, the individual grass cards and the base plain.
        for a,b in zip(rim,rim[1:]):
            for u in np.linspace(.01,.99,17):
                x,y,z = (1-u)*a+u*b
                for offset in (0.,.025,.075,.125,.18):
                    hit = grade.ray_cast((x,y+sign*offset,z+.5),(0,0,-1),1.)[0]
                    assert hit is not None and -.12 < hit.z-z < .25, (x,y,z,offset,hit)
                    count += 1
    gaps = _seat(p,blades,grade)
    assert gaps.max()<-.0039, gaps.max()
    print('Climb shoulders:',count,'surface samples,',len(blades)*3,'grass contacts')
