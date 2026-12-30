"""Support the churchyard wall and join its two returns.

The crop under the gallery has a sloping roof over it. Keep this route
clear while carrying the masonry over the last section of the descent.
"""
import bpy
import numpy as np

from approach import _mesh, _points, _translate, _sample_meshes

PREFIX = 'Cimetière • allées | '
POSTS = 'Perron de la grille | Gres'
FILL = 'Churchyard · gallery fill'


def _backfill(objs):
    soil = objs['Sol.004']
    verts = [(x,y,z) for x,h in ((111.730,-.060),(112.861,-.789))
             for y,z in ((-1.914,h),(.206,h),(.206,-.0505),(-1.914,-.0505))]
    faces = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    _mesh(FILL, soil, verts, faces, soil.data.materials[0])


def build(objs, store):
    from sacristy import _remove, _reserve
    changed = set()
    _backfill(objs)
    # Bring the earlier release's two gate piers and flanking walls to
    # the same ground contact as the later source.
    posts = objs[POSTS]
    v = _points(posts)
    low = v[:,2] < .005
    assert low.sum() == 16
    if v[low,2].max() > -.001:
        _reserve(posts,store)
        _translate(posts, low, (0,0,-.053))
        changed.add(posts.name)

    for material in ('Gres','Schiste'):
        obj = objs[PREFIX+material]
        v = _points(obj)
        start = {1504:512,1920:1408,12976:12656}[len(v)]
        end = start+34*8
        cells = v[start:end].reshape(34,8,3)
        assert abs(cells[0,:,0].min()-91.24)<.001
        assert abs(cells[26,:,1].min()-3.145)<.001
        assert abs(cells[33,:,1].min()+28.286)<.001
        p = cells.copy()

        def fit(j, axis, a, b):
            x = p[j,:,axis]
            p[j,:,axis] = np.where(x < .5*(x.min()+x.max()), a, b)
        trim = material == 'Schiste'
        # Original end course stopped short of the corner, where a tree
        # overlapped the wall. The tree has moved with all its branches.
        fit(9,0,109.24,112.077 if trim else 112.115)
        fit(10,1,2.72,4.863 if trim else 4.825)
        fit(22,1,-20.78,-19.28)
        for j in range(4):
            fit(30+j,1,-22.28-2*j,-20.78-2*j)
        fit(23,0,90.06,91.24)
        fit(24,0,88.70,90.06)
        fit(25,0,87.337,88.70)
        # The high gate return already occupies the low blocks 27–29.
        fit(26,1,4.298,4.5355 if trim else 4.577)
        if not trim:
            p[p[:,:,2]<.05,2] = -.054
        _reserve(obj,store)
        _translate(obj, slice(start,end), (p-cells).reshape(-1,3))
        _remove(obj, [(start+27*8,start+30*8)], None)
        changed.add(obj.name)
    bpy.context.view_layer.update()
    return changed


def check():
    objs = bpy.context.scene.objects
    soil = _sample_meshes([objs[n] for n in ('Sol.001','Sol.004',FILL)])
    v = _points(objs[PREFIX+'Gres'])
    first = {1480:512,1896:1408}[len(v)]
    blocks = v[first:first+31*8].reshape(31,8,3)
    posts = _points(objs[POSTS]).reshape(-1,8,3)
    checks = 0
    for cell in [*blocks,*[p for p in posts if p[:,2].min()<.05]]:
        base = cell[cell[:,2]<.05]
        assert len(base) == 4
        for a,b in zip(base, np.roll(base,-1,axis=0)):
            for x,y,z in np.linspace(a,b,21,endpoint=False):
                hit = soil.ray_cast((x,y,.2),(0,0,-1),.4)[0]
                assert hit and 0 < hit.z-z < .006, (x,y,z,hit)
                checks += 1
    assert checks == 35 * 4 * 21
    print('Churchyard: 31 boundary stones and 4 entrance bases,',checks,'supports')
