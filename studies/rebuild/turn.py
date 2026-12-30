"""Join the right side of the manor forecourt to the existing rear cobbles.

068/069 establish the front approach. The return beside the ivy and 183
establish the turn toward the ladder. The curve between the cuts is a fit
in model metres. This pass does not presume a location for the maze.
"""
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

WALL = 'Manoir • mur du parc | socle'
ORIGINAL = 'Source · ' + WALL
FRONT = 'Manoir • allée | pavageM'
GARDEN = 'Manoir • jardin • chemin | '
LAWN = GARDEN + 'pelouseArriere'
COBBLES = [GARDEN + name for name in ('socle','pierreM','pavageGrès','pavageFoncé','pavageCour')]
BED = 'Manor · side path'
PAVING = 'Manor · garden cobbles'
PITCH = .746


def _curve():
    guide = [
        (-83.405, -60.72),
        (-86.05, -60.72), (-87.90, -60.94), (-87.96, -64.12),
        (-88.00, -66.24), (-88.19, -69.70), (-88.04, -71.55),
        (-87.93, -72.91), (-87.61, -74.38), (-87.42, -75.12),
        (-87.21, -75.94), (-87.08, -76.94), (-86.40, -77.15),
    ]
    t = np.linspace(0,1,301)[:,None]
    result = []
    for i in range(0, len(guide)-1, 3):
        a,b,c,d = np.array(guide[i:i+4])
        pts = (1-t)**3*a + 3*t*(1-t)**2*b + 3*(1-t)*t**2*c + t**3*d
        result.extend(pts[:-1])
    return np.array(result+[guide[-1]])


def _sample(p, spacing):
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    points = np.column_stack([np.interp(np.arange(0, s[-1], spacing), s, q) for q in p.T])
    tangent = np.gradient(points, axis=0)
    normal = tangent[:,::-1] * [-1,1] / np.linalg.norm(tangent, axis=1)[:,None]
    return points, normal


def _coords(obj):
    co = np.empty((len(obj.data.vertices),3), np.float32)
    obj.data.vertices.foreach_get('co', co.ravel())
    m = np.asarray(obj.matrix_basis)
    return co @ m[:3,:3].T + m[:3,3]


def _faces(obj):
    f = np.empty((len(obj.data.loop_triangles), 3), np.int32)
    obj.data.loop_triangles.foreach_get('vertices', f.ravel())
    return f


def _open(reserve):
    wall = bpy.context.scene.objects[WALL]
    if wall.parent or wall.modifiers or wall.data.shape_keys:
        raise ValueError('Expected static garden wall')
    source = wall.copy()
    source.name = ORIGINAL
    reserve.objects.link(source)
    wall.data = wall.data.copy()
    p = _coords(wall)
    # Keep the long iron-topped side intact. Shorten only its solid return,
    # by four of the source masonry units, including the coping.
    if len(p) == 600:
        ids = np.flatnonzero(p[:,0] > -90)
        if len(ids) != 8 or np.max(abs(p[ids,0]+85.707)) > .002:
            raise ValueError('Unexpected garden corner')
        inv = wall.matrix_basis.inverted()
        for i in ids:
            p[i,0] -= 4*PITCH
            wall.data.vertices[int(i)].co = inv @ Vector(p[i])
    elif len(p) == 896:
        # The earlier source stores the return in separate blocks.
        bm = bmesh.new()
        try:
            bm.from_mesh(wall.data)
            blocks = list(bm.verts)[720:784]
            if np.min(p[720:784,0]) < -88.71 or np.max(p[784:,0]) > -88.68:
                raise ValueError('Unexpected masonry courses')
            for v in bm.verts:
                if p[v.index,2] < -.04:
                    v.co.z -= .005
            bmesh.ops.delete(bm, geom=blocks, context='VERTS')
            bm.to_mesh(wall.data)
        finally:
            bm.free()
    else:
        raise ValueError('Unexpected garden wall')
    wall.data.update()


def _mesh(name, coords, faces, sources):
    data = bpy.data.meshes.new(name)
    data.from_pydata(coords, [], faces)
    for key in sources:
        data.materials.append(bpy.context.scene.objects[key].data.materials[0])
    data.update()
    obj = bpy.data.objects.new(name, data)
    for collection in bpy.context.scene.objects[LAWN].users_collection:
        collection.objects.link(obj)
    return data


def _width(y):
    return np.interp(y, [-72.0, -69.0, -65.0, -60.7], [.54, .61, .68, .70])


def _bed():
    # End the foundation just below the existing rear lawn. Each cobble
    # penetrates this bed or the lawn, including at the transition.
    path, normal = _sample(_curve(), .18)
    p, faces = [], [(3,2,1,0)]
    for q,n in zip(path, normal):
        left, right = q+_width(q[1])*n, q-_width(q[1])*n
        j = len(p)
        p.extend([(*right,-.080), (*left,-.080), (*left,.008), (*right,.008)])
        if j:
            for i in range(4):
                a,b = j+i,j+(i+1)%4
                faces.append((a-4,b-4,b,a))
        if max(left[1],right[1]) < -73.42:
            break
    faces.append(tuple(range(j,j+4)))
    _mesh(BED,p,faces,[LAWN])


def _stones():
    objects = bpy.context.scene.objects
    blocks, slots = [], []
    for i,key in enumerate(COBBLES):
        pieces = _coords(objects[key]).reshape(-1,28,3)
        blocks.extend(pieces)
        slots.extend([i]*len(pieces))
    source = np.array(blocks)
    centers = source[:,:27:3,:2].mean(1)
    local = source[:,:,:2]-centers[:,None,:]
    reach = np.linalg.norm(local,axis=2).max(1)
    rng = np.random.default_rng(183)
    path, normal = _sample(_curve(), .236)
    spots = []
    for i,(q,n) in enumerate(zip(path, normal)):
        if not i or q[1] < -76.8:
            continue
        w = _width(q[1])
        count = 5 if w > .585 else 4
        for d in np.linspace(-w+.14,w-.14,count):
            pt = q + n*d + rng.uniform(-.025,.025,2)
            if np.min(np.linalg.norm(centers-pt,axis=1)-reach) > .145:
                spots.append(pt)
    spots = np.array(spots)
    dist = np.linalg.norm(spots[:,None,:]-spots[None,:,:],axis=2)
    np.fill_diagonal(dist, np.inf)
    radii = np.minimum(.126,.5*dist.min(1)-.004)
    # Each donor has three rings of nine and a raised centre.
    tri = _faces(objects[COBBLES[0]])[:45]
    assert tri.max() == 27 and len(blocks) == 519
    faces, points, materials = [], [], []
    for pt,r in zip(spots,radii):
        j = rng.integers(len(source))
        v = source[j].copy()
        v[:,:2] = pt+local[j]*(r/reach[j])
        v[:27:3,2] = -.007
        size = len(points)
        points.extend(v.tolist())
        faces.extend((tri+size).tolist())
        faces.append(tuple(range(size+24,size-1,-3)))
        materials.extend([slots[j]]*46)
    data = _mesh(PAVING,points,faces,COBBLES)
    data.polygons.foreach_set('material_index', np.array(materials,np.int32))
    data.update()
    print('Side path cobbles',len(spots))


def _clearance(samples):
    # Project structural triangles and branches into plan. Ignore short turf.
    cells = []
    for obj in bpy.context.scene.objects:
        if not obj.name.startswith(('Manoir •', 'Ель · 4651', 'Sapins • vallée.942')):
            continue
        if obj.type != 'MESH' or obj.hide_render:
            continue
        bottom = .30 if obj.name.startswith('Manoir • jardin • herbes') else .12
        corners = np.array([obj.matrix_basis @ Vector(c) for c in obj.bound_box])
        if (corners.min(0)>[-78,-57,1.95]).any() or (corners.max(0)<[-90,-80,bottom]).any():
            continue
        tri = _coords(obj)[_faces(obj)]
        keep = ((tri.min(1)<[-78,-57,1.95]).all(1) & (tri.max(1)>[-90,-80,bottom]).all(1))
        cells.append(tri[keep,:,:2])
    tris = np.vstack(cells)
    lo,hi = tris.min(1),tris.max(1)
    minimum = .8
    for q in samples:
        mask = (lo[:,0]<q[0]+.8)&(hi[:,0]>q[0]-.8)&(lo[:,1]<q[1]+.8)&(hi[:,1]>q[1]-.8)
        if not mask.any():
            continue
        a = tris[mask]-q
        e = np.roll(a,-1,axis=1)-a
        cross = a[:,:,0]*e[:,:,1]-a[:,:,1]*e[:,:,0]
        if (cross>0).all(1).any() or (cross<0).all(1).any():
            raise ValueError('Garden path intersects geometry')
        t = np.clip(-(a*e).sum(2)/np.maximum((e*e).sum(2),1e-12),0,1)
        minimum = min(minimum,np.linalg.norm(a+e*t[:,:,None],axis=2).min())
    return minimum


def check():
    objects = bpy.context.scene.objects
    wall = objects[WALL]
    old = bpy.data.objects[ORIGINAL]
    expected = _coords(old)
    assert old.data != wall.data and abs(expected[:,0].max()+85.706)<.002
    if len(expected) == 600:
        expected[expected[:,0] > -90,0] -= 4*PITCH
    else:
        expected = np.delete(expected, np.s_[720:784], axis=0)
        expected[expected[:,2] < -.04,2] -= .005
    assert np.max(abs(_coords(wall)-expected)) < .00002
    assert abs(expected[:,0].max()+88.690)<.002
    # Each new basal ring must sit below the path surface. The enclosing
    # disks of the cobbles should stay separate on the inside of each bend.
    blocks = _coords(objects[PAVING]).reshape(-1,28,3)
    assert blocks[:,:27:3,2].max() < .001
    centers = blocks[:,:27:3,:2].mean(1)
    radius = np.linalg.norm(blocks[:,:,:2]-centers[:,None],axis=2).max(1)
    gap = np.linalg.norm(centers[:,None]-centers[None],axis=2)-radius[:,None]-radius[None]
    np.fill_diagonal(gap,np.inf)
    assert gap.min() > .006
    path = np.vstack(([[-82.45,-60.72]], _curve(), [
        [-85.45,-77.22],[-84.48,-76.96],[-83.52,-76.59],[-82.7,-76.43],
        [-81.5,-76.43],[-80.3,-76.59],[-79.1,-76.77]]))
    points,normal = _sample(path,.05)
    width = _clearance(points)
    assert width >= .58, width
    verts, faces = [], []
    for key in [FRONT,BED,PAVING,LAWN]+COBBLES:
        obj = objects[key]
        faces.extend((_faces(obj)+len(verts)).tolist())
        verts.extend(_coords(obj).tolist())
    floor = BVHTree.FromPolygons(verts,faces,all_triangles=True)
    highest = 0
    for d in np.linspace(-.45,.45,11):
        hits = [floor.ray_cast((x,y,.12),(0,0,-1),.13)[0] for x,y in points+normal*d]
        if any(h is None for h in hits):
            raise ValueError('Gap at manor paving')
        highest = max(highest, float(np.abs(np.diff([h.z for h in hits])).max()))
    assert highest < .060
    print('Manor side path: radius (m)', round(width,3), 'max step (m)',round(highest,4))


def build(reserve):
    if any(k in bpy.data.objects for k in (ORIGINAL,BED,PAVING)):
        raise ValueError('Run once on the placed manor')
    _open(reserve)
    _bed()
    _stones()
    bpy.context.view_layer.update()
    check()
    return {WALL,BED,PAVING}
