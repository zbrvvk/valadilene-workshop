"""Check the exterior walk from the existing garden fork to the manor.

00:58:25 and 00:58:37 show the bordered walk and the court. At 00:58:43 the
path passes the ivy. The intermediate plan and the two narrow steps over
the edging are inherited model choices. No diagonal through the maze is
implied by this test. Run after garden, station, turn and rear_grade.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from turn import FRONT, BED, _coords, _faces


SHARED = 'Map · Shared town surfaces'
GUIDES = 'AUDIT_XXVII_CONTINUITY_STAGE4'
OLD = 'Before walk · '
FOUNDATION = 'Manor · forecourt bedding'
COURT = 'Manoir • allée | '
EARTH = COURT+'terreM'
BASE = COURT+'socle'
STEPS = ('Manoir • raccord', 'Manoir • raccord.001')
RUNS = (
    ('Allée.015', 'Allée.016', 'Allée.017'),
    ('Bordure.030', 'Bordure.032', 'Bordure.034'),
    ('Bordure.031', 'Bordure.033', 'Bordure.035'),
)


def _guides():
    # The older local file also links measurement curves directly into
    # the two overviews, bypassing the annotation layer's render exclusion.
    layer = bpy.data.collections.get(GUIDES)
    if layer is None:
        return set()
    shared = bpy.data.collections[SHARED]
    changed = set()
    for obj in layer.objects:
        if not obj.name.startswith('AUDIT_') or obj.type not in ('CURVE','FONT'):
            raise ValueError('Unexpected item in the route annotations')
        if obj.name in shared.objects:
            shared.objects.unlink(obj)
            changed.add(obj.name)
    layer.hide_render = layer.hide_viewport = True
    return changed


def _edit(obj, points, reserve):
    ids = np.flatnonzero(np.max(abs(_coords(obj)-points), axis=1) > .0001)
    if not len(ids):
        return set()
    if obj.parent or obj.modifiers or obj.data.shape_keys or OLD+obj.name in bpy.data.objects:
        raise ValueError('Expected static path element: '+obj.name)
    old = obj.copy()
    old.name = OLD+obj.name
    reserve.objects.link(old)
    obj.data = obj.data.copy()
    inverse = np.linalg.inv(np.array(obj.matrix_basis))
    local = points[ids] @ inverse[:3,:3].T + inverse[:3,3]
    for i,p in zip(ids, local):
        obj.data.vertices[int(i)].co = p
    obj.data.update()
    return {obj.name}


def _ends(p, right):
    # Top two corners, ordered across the lane, at each end.
    assert len(p) == 8
    top = np.flatnonzero(p[:,2] > 0)
    order = top[np.argsort(p[top,0])]
    if right:
        order = order[::-1]
    return [ids[np.argsort(p[ids,1])] for ids in (order[:2], order[2:])]


def _mitre(a,b):
    # Intersect the existing long edges. Keep the old axes and widths.
    j,k = _ends(a, False)
    m,n = _ends(b, True)
    for i,r,o,t in zip(j,k,m,n):
        if np.linalg.norm(a[i,:2]-b[o,:2]) < .0002:
            continue
        u,v = a[r,:2]-a[i,:2], b[t,:2]-b[o,:2]
        h = np.linalg.solve(np.column_stack([u,-v]), b[o,:2]-a[i,:2])[0]
        xy = a[i,:2]+h*u
        for p,w in ((a,i), (b,o)):
            mask = np.linalg.norm(p[:,:2]-p[w,:2],axis=1) < .001
            if mask.sum() != 2 or np.linalg.norm(p[w,:2]-xy) > .08:
                raise ValueError('Unexpected alley joint')
            p[mask,:2] = xy


def _seams(reserve):
    objects = bpy.context.scene.objects
    changed = set()
    for run in RUNS:
        a,b,c = [_coords(objects[n]) for n in run]
        _mitre(a,b)
        _mitre(b,c)
        for key,p in zip(run,(a,b,c)):
            changed.update(_edit(objects[key], p, reserve))

    # The earlier download has a gap between the east step and the edging.
    # Fit both risers to the same three existing stones as the later model.
    obj = objects[BASE]
    p = _coords(obj).reshape(-1,8,3)
    centers = p.mean(axis=1)
    crossing = (centers[:,0] > -74) & (abs(centers[:,1]+53.15) < .93)
    assert crossing.sum() == 3
    x = p[crossing,:,0]
    feet = crossing[:,None] & (p[:,:,2] < .04)
    assert feet.sum() == 12
    p[:,:,2][feet] = -.0525
    changed.update(_edit(obj, p.reshape(-1,3), reserve))
    for key, target, edge in zip(STEPS, (x.max(), x.min()), (np.min, np.max)):
        obj = objects[key]
        p = _coords(obj)
        assert len(p) == 8 and abs(edge(p[:,0])-target) < .09
        p[abs(p[:,0]-edge(p[:,0])) < .001,0] = target
        p[p[:,2] < 0,2] = -.0525
        changed.update(_edit(obj, p, reserve))
    return changed


def _bed():
    # The old units stop 17.5 mm and 2.5 mm short of the terrain. Support
    # the 34 rows and two L-shaped wings without coating the tiled surface.
    points, faces = [], []
    def patch(outline, top):
        n = len(outline)
        start = len(points)
        points.extend((x,y,z) for z in (-.082,top) for x,y in outline)
        faces.append(tuple(range(start,start+n))[::-1])
        faces.append(tuple(range(start+n,start+2*n)))
        for i in range(n):
            a,b = start+i, start+(i+1)%n
            faces.append((a,b,b+n,a+n))

    patch([(-78.51,-57.44), (-73.49,-57.44), (-73.49,-42.29), (-78.51,-42.29)], .021)
    left = [(-83.406,-63.153), (-78.402,-63.153), (-78.402,-61.264),
            (-80.492,-61.264), (-80.492,-57.974), (-83.406,-57.974)]
    patch(left, .012)
    patch([(-152-x,y) for x,y in reversed(left)], .012)
    source = bpy.context.scene.objects[EARTH]
    mesh = bpy.data.meshes.new(FOUNDATION)
    mesh.from_pydata(points, [], faces)
    mesh.materials.append(source.data.materials[0])
    mesh.update()
    obj = bpy.data.objects.new(FOUNDATION, mesh)
    obj.color = source.color
    for collection in source.users_collection:
        collection.objects.link(obj)


def _track():
    # Sample the existing path, passing between the two planted corners
    # before the steps. End on the first section checked by turn.check().
    guide = np.array([
        (-35.,-40.4), (-35.19,-41.38), (-35.19,-43.75), (-35.41,-44.36),
        (-35.99,-44.96), (-36.33,-45.49), (-36.55,-46.23), (-36.79,-46.85),
        (-37.14,-47.17), (-43.89,-48.72), (-50.62,-50.27), (-67,-53.15),
        (-70.9,-53.15), (-71.65,-53.35), (-72.04,-53.30), (-72.37,-53.14),
        (-72.65,-53.02), (-72.98,-53.04), (-73.34,-53.15), (-76,-53.2),
        (-76,-57.86), (-76.5,-58.45), (-78.66,-58.65), (-80.78,-58.88),
        (-81.60,-59.94), (-82.45,-60.72), (-83.405,-60.72)])
    s = np.r_[0., np.cumsum(np.linalg.norm(np.diff(guide,axis=0), axis=1))]
    d = np.linspace(0,s[-1],int(np.ceil(s[-1]/.025))+1)
    path = np.column_stack([np.interp(d,s,p) for p in guide.T])
    normal = np.gradient(path,axis=0)[:,::-1]*[-1,1]
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    return path,normal


def _support(objects):
    pavement = objects[FRONT]
    units = _coords(pavement).reshape(-1,8,3)
    assert len(units) == 456
    obj = objects[FOUNDATION]
    for slab in units:
        x,y = slab[:,:2].mean(0)
        hit, p, _, _ = obj.ray_cast((x,y,.13),(0,0,-1))
        assert hit and slab[:,2].min() < p.z < slab[:,2].max()-.008, (x,y)
    for run in RUNS:
        for a,b in zip(run,run[1:]):
            u,v = _coords(objects[a]), _coords(objects[b])
            assert np.max(abs(u[_ends(u,False)[0]]-v[_ends(v,True)[0]])) < .0002


def _floor(objects):
    keys = [k for run in RUNS for k in run]
    keys.extend([
        'Labyrinthe • prairie | mousseM', 'Labyrinthe • raccord | gravier',
        'Мощение · 1102', 'Мощение · 1114', 'Allée.010', 'Bordure.020', 'Bordure.021',
        *STEPS, BASE, COURT+'pierreM', COURT+'marchesM', FRONT, EARTH, FOUNDATION, BED,
        'Manoir • VIII | Dalles de cour', 'Manoir • VIII | Pavé lessivé',
        'Manoir • VIII | Grès enfumé', 'Manoir • pavés | pavageCour',
        'Manoir • pavés | pavageGrès', 'Manoir • pavés | pavageFoncé'])
    vertices, faces = [], []
    for name in keys:
        obj = objects[name]
        faces.extend((_faces(obj)+len(vertices)).tolist())
        vertices.extend(_coords(obj).tolist())
    return BVHTree.FromPolygons(vertices,faces,all_triangles=True)


def _headroom(objects, path):
    # Project nearby faces into plan. Treat the low trim on the three curb
    # stones as part of the step. Ignore ground clover, but include leaves
    # on the branches that narrow the approach immediately before it.
    groups = ('Manoir • jardin | ', 'Manoir • VIII | ', 'Manoir • pelouse | ',
              'Manoir • perron | ', 'Manoir • gardes du perron | ', COURT,
              'Manoir • lanternes | ', 'Parc • mur | ', 'Parvis • allées | ',
              'Parvis • herbe | ', '072 · ', 'X 11 · Gare',
              'Labyrinthe • croisements | feuille', 'Labyrinthe • croisements | ifM')
    chunks = np.array_split(path, 20)
    boxes = [(p.min(0)-.60, p.max(0)+.60) for p in chunks]
    bins = [[] for _ in chunks]
    for obj in objects:
        if obj.type != 'MESH' or obj.hide_render or not obj.name.startswith(groups):
            continue
        tris = _coords(obj)[_faces(obj)]
        lo,hi = tris.min(1), tris.max(1)
        step = ((lo[:,0] > -74.) & (hi[:,0] < -73.) &
                (lo[:,1] > -54.2) & (hi[:,1] < -52.2))
        active = (hi[:,2] > np.where(step,.38,.12)) & (lo[:,2] < 2.38)
        if not active.any():
            continue
        lo,hi = lo[active,:2], hi[active,:2]
        tris = tris[active,:,:2]
        for buf,(a,b) in zip(bins, boxes):
            mask = ((lo < b) & (hi > a)).all(1)
            if mask.any():
                buf.append(tris[mask])

    radius = .60
    for samples, group in zip(chunks, bins):
        if not group:
            continue
        triangles = np.concatenate(group)
        lo,hi = triangles.min(1), triangles.max(1)
        for p in samples:
            a = triangles[((lo < p+radius) & (hi > p-radius)).all(1)]-p
            if not len(a):
                continue
            e = np.roll(a,-1,axis=1)-a
            d = a[:,:,0]*e[:,:,1]-a[:,:,1]*e[:,:,0]
            if (d > 0).all(1).any() or (d < 0).all(1).any():
                raise ValueError('Garden walk enters a solid')
            t = np.clip(-(a*e).sum(2)/np.maximum((e*e).sum(2),1e-12),0,1)
            radius = min(radius, np.linalg.norm(a+e*t[:,:,None],axis=2).min())
    # A sample is never farther than half a 25 mm interval along the line.
    assert radius > .45+.0125, radius
    return float(radius)


def check():
    objs = bpy.context.scene.objects
    layer = bpy.data.collections.get(GUIDES)
    if layer:
        assert layer.hide_viewport and layer.hide_render
        assert not any(o.name.startswith('AUDIT_') for o in bpy.data.collections[SHARED].objects)
    _support(objs)
    path,normal = _track()
    radius = _headroom(objs, path)
    floor = _floor(objs)
    maximum = 0.
    for offset in np.linspace(-.45,.45,21):
        xy = path+normal*offset
        hits = [floor.ray_cast((x,y,.45),(0,0,-1),.462)[0] for x,y in xy]
        if any(p is None for p in hits):
            raise ValueError('Missing garden surface')
        heights = np.array([p.z for p in hits])
        x = xy[:,0]
        step = (x > -74.01) & (x < -73.01)
        jump = abs(np.diff(heights))
        assert .365 < heights[step].max() < .373 and jump.max() < .195
        maximum = max(maximum, jump[~(step[1:]|step[:-1])].max())
    assert maximum < .060, maximum
    print('Garden approach: 456 bedded units,', len(path)*21,
          'walk samples, maximum rise off the steps', round(float(maximum),4),
          'minimum sampled radius', round(radius,4))


def build(reserve):
    if FOUNDATION in bpy.data.objects:
        raise ValueError('Run once on the placed manor')
    changed = _guides() | _seams(reserve)
    _bed()
    bpy.context.view_layer.update()
    check()
    return changed | {FOUNDATION}
