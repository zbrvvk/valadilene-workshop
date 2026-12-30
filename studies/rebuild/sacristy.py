"""Fit the sacristy to the last bay of the churchyard walk.

The approach and reverse views establish a wooden door beyond the lift.
The centre, depth, roof and planting positions are inferred. Use after the
quarter turn. The earlier closed doors are retained in both locations.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from approach import _points, _translate, _mesh, _duplicate, _sample_meshes

TITLE = 'Sacristy · '
SITE = 'Sacristie • '
SEATS = ('raccord', 'raccord.001', 'linteau', 'panneau du passage')
WALL = 'Chapelle • nef orientale | '
COPSE = 'Cimetière • allées | '
LIFT = 'Tribune • perron oriental'
CENTER = 110.66
YBASE = 90.059
TURN = Matrix(((0, 1, 0, CENTER+9.14), (-1, 0, 0, YBASE),
               (0, 0, 1, 0), (0, 0, 0, 1)))
CLEAR = .61
FLOOR = .933
HEAD = 3.40
# Source vertex groups. Each tree spans wood, needles and hanging foliage.
# The second also has a later set of branches and two leaf materials.
TREES = {
    'tronc': ((834, 1668), (2502, 3336), (8092, 9204), (5636, 5868), (4504,4838)),
    'if0': ((10574, 20953), (31668, 42401), (77689, 79123), (69979,72328)),
    'if2': ((7920, 15942), (23919, 31629), (68334, 69915), (64155, 65190), (57210,59661)),
    'Lichen': ((12258, 20097), (27645, 35442), (97887, 99393), (92598, 94956), (79068,83484)),
}
DELTAS = ((4.46, -.63, 0.), (4.8, .11, 0.), (8.40, -1.99, -.064), (2.52, 1.94, 0.))
FIRS = {195: (11.99, 3.12, 0.), 350: (9.22, 1.01, 0.)}


def _reserve(obj, store):
    if store is not None:
        copy = obj.copy()
        copy.name = 'Old aisle · ' + obj.name
        store.objects.link(copy)


def _orchard(objs, store):
    from slope import _faces
    edits = set()
    for suffix, spans in TREES.items():
        obj = objs[COPSE+suffix]
        _reserve(obj, store)
        labels = np.zeros(len(obj.data.vertices), np.int8)
        for i, (a,b) in enumerate(spans):
            labels[a:b] = 4 if i == len(spans)-1 else (1,2,3,2)[i]
        assert not np.ptp(labels[_faces(obj)], axis=1).any(), suffix
        for i, move in enumerate(DELTAS, 1):
            _translate(obj, labels == i, move)
        edits.add(obj.name)
    for n, move in FIRS.items():
        obj = objs['Sapins • vallée.'+str(n)]
        obj.location += Vector(move)
        edits.add(obj.name)
    return edits


def _remove(obj, ranges, store):
    """Remove disconnected source pieces only, preserving UVs on other faces."""
    from slope import _faces
    _reserve(obj, store)
    ids = np.zeros(len(obj.data.vertices), bool)
    for a,b in ranges:
        ids[a:b] = True
    assert not np.ptp(ids[_faces(obj)].astype(int), axis=1).any()
    obj.data = obj.data.copy()
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        discard = [v for v, drop in zip(bm.verts, ids, strict=True) if drop]
        bmesh.ops.delete(bm, geom=discard, context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def _boxes(name, source, regions, bevel=0.):
    verts, faces = [], []
    for a,b,c,d,e,f in regions:
        assert a < b and c < d and e < f, (name, a,b,c,d,e,f)
        k = len(verts)
        verts.extend((x, y, z) for z in (e, f) for x,y in ((a,c),(b,c),(b,d),(a,d)))
        faces.extend(tuple(j+k for j in side) for side in
                     ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
    obj = _mesh(TITLE+name, source, verts, faces, source.data.materials[0])
    if bevel:
        edge = obj.modifiers.new('Edge wear', 'BEVEL')
        edge.width, edge.segments = bevel, 2
    return obj


def _room(objs, store):
    """Keep the original partition in the tower. Move the furnished room rigidly."""
    changed = set()
    for obj in list(objs):
        if not obj.name.startswith(SITE):
            continue
        if obj.name.removeprefix(SITE) in SEATS:
            obj = _duplicate(obj, TITLE+obj.name.removeprefix(SITE))
        else:
            changed.add(obj.name)
        assert not obj.parent and obj.rotation_mode == 'XYZ'
        obj.location = TURN @ obj.location
        obj.rotation_euler.z -= math.pi/2
    bpy.context.view_layer.update()
    a,b = CENTER-CLEAR, CENTER+CLEAR
    # The plaster behind the radiating transom and the two base strips
    # were continuous in the study. Carry their profiles up to the opening.
    plaster = objs[SITE+'tapis | platre']
    timber = objs[SITE+'tapis | bois']
    assert len(plaster.data.vertices) == 32 and len(timber.data.vertices) == 176
    p = _points(plaster)[24:32]
    x0,y0,z0 = p.min(0)
    x1,y1,z1 = p.max(0)
    assert abs(y0+13.834)<.002 and x0 < a < b < x1
    _remove(plaster, [(24,32)], store)
    _boxes('plaster', plaster, [(x0,a,y0,y1,z0,z1), (b,x1,y0,y1,z0,z1),
                                (a,b,y0,y1,HEAD,z1)])
    regions = []
    for i in (96,112):
        v = _points(timber)[i:i+8]
        lo, y, bottom = v.min(0)
        hi, Y, top = v.max(0)
        assert lo < a < b < hi
        regions.extend(((lo,a,y,Y,bottom,top), (b,hi,y,Y,bottom,top)))
    _remove(timber, [(96,104), (112,120)], store)
    _boxes('baseboard', timber, regions)
    return changed


def _opening(objs, store):
    # Six independent triangles make up the two long sides of the last
    # masonry panel. Keep the adjacent lift recess and all the buttresses.
    wall = objs[WALL+'TerreCuite']
    v = _points(wall)
    ids = (1487, 1499, 1502, 1520, 1523, 1532)
    assert len(v) == 1601
    faces = np.array([v[i:i+3] for i in ids])
    assert np.ptp(faces[:,:,1], axis=1).max() < .0001
    area = np.linalg.norm(np.cross(faces[:,1]-faces[:,0], faces[:,2]-faces[:,0]),axis=1)
    assert abs(area.sum()/4 - (112.031-103.734)*7.99)<.001
    _remove(wall, [(i,i+3) for i in ids], store)
    verts, polys = [], []
    a,b = CENTER-CLEAR, CENTER+CLEAR
    for y, flip in ((-13.984, False),(-13.852, True)):
        for x,X,z,Z in ((103.734,a,-.001,7.989), (b,112.031,-.001,7.989),
                        (a,b,-.001,FLOOR), (a,b,HEAD,7.989)):
            k = len(verts)
            verts.extend(((x,y,z),(X,y,z),(X,y,Z),(x,y,Z)))
            face = (k,k+1,k+2,k+3)
            polys.append(face[::-1] if flip else face)
    _mesh(TITLE+'opening', wall, verts, polys, wall.data.materials[0])
    chalk = objs[WALL+'Craie']
    assert len(chalk.data.vertices) == 200
    _remove(chalk, [(16,20),(92,128)], store)
    _boxes('sill ends', chalk, [(103.734,a,-14.1305,-13.9055,.875,.974),
                               (b,112.031,-14.1305,-13.9055,.875,.974)])
    return {wall.name, chalk.name}


def _housing(objs):
    """Enclose the previously open side beyond the organ loft."""
    stone = objs[WALL+'Schiste']
    brick = objs[WALL+'TerreCuite']
    _boxes('foundation', stone, [
        (104.12,112.031,-13.852,-8.58,-.074,.791),
        (104.12,106.098,-13.84,-8.68,.789,.932),
    ])
    _boxes('return walls', brick, [
        (104.12,112.031,-8.665,-8.58,.789,7.989),
        (111.90,112.031,-13.852,-8.665,.789,7.989),
        (104.12,104.245,-13.852,-8.665,.789,4.535),
        (104.20,104.325,-13.852,-8.665,4.535,7.989),
    ])
    _boxes('ceiling', objs[SITE+'tapis | platre'], [
        (104.245,111.9,-13.852,-8.665,4.032,4.155)])
    # A pitched return roof, tucked under the taller choir roof.
    yz = [(-14.05,7.989),(-11.28,9.37),(-8.49,7.989)]
    pts = [(x,y,z) for x in (104.2,112.031) for y,z in yz]
    polys = [(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)]
    _mesh(TITLE+'gable', brick, pts, polys, brick.data.materials[0])
    for i, (p,q) in enumerate(zip(yz,yz[1:])):
        pts = [(x,y,z+h) for h in (0,.085) for x,(y,z) in
               ((104.20,p),(112.105,p),(112.105,q),(104.20,q))]
        polys = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        _mesh(TITLE+'slate '+str(i+1), stone, pts, polys, objs['Parvis • ardoise'].data.materials[0])


def build(objs, store):
    changed = _orchard(objs, store)
    _exterior(objs)
    _stairs(objs)
    changed.update(_room(objs, store))
    changed.update(_opening(objs, store))
    _housing(objs)
    import perimeter
    changed.update(perimeter.build(objs,store))
    import ash
    ash.build(objs)
    bpy.context.view_layer.update()
    return changed


def _exterior(objs):
    """Use the exterior face of the roundel door, with its matching transom."""
    from slope import _faces
    for key in ('bois','noyer','miel','laiton','patine','fonte','verre','cobalt'):
        obj = objs[SITE+'portes | '+key]
        source = _points(obj)
        triangles = _faces(obj)
        selected = ((source[:,0] > 103.41) & (abs(source[:,1]+9.14) < .665)
                    & (source[:,2] < 3.39))
        # Omit the tall inner mouldings and anything connected to them.
        while True:
            mixed = triangles[np.ptp(selected[triangles].astype(int), axis=1)>0]
            if not len(mixed):
                break
            selected[mixed.ravel()] = False
        assert np.any(selected), key
        remap = np.cumsum(selected)-1
        v = source[selected]
        p = np.column_stack((CENTER-(v[:,1]+9.14)*.99,
                             -14.014+v[:,0]-103.623, v[:,2]))
        faces = [tuple(remap[i] for i in poly.vertices)
                 for poly in obj.data.polygons if selected[poly.vertices[0]]]
        _mesh(TITLE+'outside '+key, obj, p.tolist(), faces, obj.data.materials[0])

    # The lining fills the gap between the recessed inner leaf and
    # the outer woodwork. The door is closed, as in the side view.
    wood = objs[SITE+'portes | noyer']
    _boxes('leaf core', wood, [(CENTER-.54,CENTER+.54,-13.915,-13.69,.934,2.715)])
    _boxes('door lining', wood, [(CENTER-.612,CENTER-.54,-13.984,-13.73,.934,2.719),
                                 (CENTER+.54,CENTER+.612,-13.984,-13.73,.934,2.719)])
    _arch(objs, 'fanlight', wood, .542, .605, -14.085, -13.738, 2.717)
    _arch(objs, 'outer arch', objs[WALL+'Schiste'], .607, .678, -14.108, -13.985, 2.717)
    _arch(objs, 'bronze bead', objs[SITE+'portes | laiton'], .592, .608, -14.097, -14.084, 2.717)


def _arch(objs, title, source, inner, outer, front, rear, spring):
    verts, faces = [], []
    for j in range(33):
        a = j*math.pi/32
        k = len(verts)
        verts.extend((CENTER+r*math.cos(a),y,spring+r*math.sin(a))
                     for r,y in ((inner,front),(outer,front),(outer,rear),(inner,rear)))
        if j:
            for i in range(4):
                a,b = k+i,k+(i+1)%4
                faces.append((a-4,b-4,b,a))
    faces.extend(((3,2,1,0),(128,129,130,131)))
    _mesh(TITLE+title, source, verts, faces, source.data.materials[0])


def _stairs(objs):
    """Fit a short stair to the existing stone plinth below the last bay."""
    def depth(y):
        return -15.496 + (y+15.367)*.91
    stone = objs[LIFT]
    # Continue the existing parvis bed below the thin independent setts.
    # Otherwise their open joints expose the soil 50 mm below the walk.
    _boxes('bedding', objs['Tribune • jonction du parvis'], [
        (102.476,112.115,-18.977,-16.878,-.077,-.006),
        (92.966,102.476,-17.062,-16.878,-.077,-.006),
        (92.336,102.476,-18.977,-18.689,-.077,-.006),
    ])
    width = .89
    left,right = CENTER-width,CENTER+width
    # A single closed solid, with vertical risers and a level landing.
    contour = [(-17.618,-.085)]
    for i in range(5):
        y = depth(-17.582+i*.269) if i else -17.618
        if i:
            contour.append((y, i*FLOOR/5))
        contour.append((y, (i+1)*FLOOR/5))
    contour.extend(((depth(-15.367),FLOOR), (depth(-15.367),-.085)))
    n = len(contour)
    pts = [(x,y,z) for x in (left,right) for y,z in contour]
    faces = [tuple(range(n)),tuple(range(2*n-1,n-1,-1))]
    for i in range(n):
        j = (i+1)%n
        faces.append((i,i+n,j+n,j))
    stairs = _mesh(TITLE+'stairs', stone, pts, faces, stone.data.materials[0])
    bevel = stairs.modifiers.new('Worn nosings', 'BEVEL')
    bevel.width, bevel.segments = .004, 2
    # Reuse the full left and right rails as one pair, including the feet.
    for suffix in ('.001','.002'):
        anchor = objs[LIFT+suffix]
        p = _points(anchor)
        p[:,0] = CENTER + .82*(p[:,0]-101.519)
        p[:,1] = depth(p[:,1])
        p[:,2] *= FLOOR/.74
        _mesh(TITLE+'rail'+suffix, anchor, p.tolist(),
              [tuple(f.vertices) for f in anchor.data.polygons], anchor.data.materials[0])

    # The plinth has an existing chalk cap across the opening.
    # The centre of the landing sits slightly above its upper edge.
    _boxes('landing', stone, [(CENTER-.640,CENTER+.640,-15.498,-14.129,.915,.939),
                              (CENTER-.640,CENTER+.640,-15.28,-14.135,-.07,.915),
                              (CENTER-.61,CENTER+.61,-14.1305,-13.844,.875,FLOOR)])


def _region(objs, lo, hi, skip):
    """Clip triangle candidates by bounds before building a local ray index."""
    from slope import _faces
    from mathutils.bvhtree import BVHTree
    corners = []
    triangles = []
    owners = []
    offset = 0
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in objs:
        if obj.type != 'MESH' or obj.hide_render or not obj.visible_get() or skip(obj.name):
            continue
        p = np.asarray(obj.bound_box)
        m = np.asarray(obj.matrix_world)
        p = p @ m[:3,:3].T + m[:3,3]
        if (p.min(0)>hi).any() or (p.max(0)<lo).any():
            continue
        active = obj.evaluated_get(deps)
        points = _points(active)
        faces = _faces(active)
        use = np.ones(len(faces), bool)
        for i in range(3):
            axes = points[:,i][faces]
            use &= (axes.min(1)<=hi[i]) & (axes.max(1)>=lo[i])
        if not use.any():
            continue
        ids, index = np.unique(faces[use].ravel(), return_inverse=True)
        corners.append(points[ids])
        triangles.append(index.reshape(-1,3)+offset)
        offset += len(ids)
        owners.extend([obj.name]*int(use.sum()))
    return BVHTree.FromPolygons(np.vstack(corners), np.vstack(triangles), all_triangles=True), owners


def _check_room(objects):
    inside = [o for o in objects if o.name.startswith(SITE)
              and o.name.removeprefix(SITE) not in SEATS]
    room = _sample_meshes(inside)
    old, names = _region(objects, (105.86,-14.14,.66), (112.03,-8.36,4.13),
                         lambda n:n.startswith((SITE,TITLE)))
    conflicts = {names[j] for i,j in room.overlap(old)}
    assert not conflicts, conflicts
    furniture = _region(objects, (105.5,-21.7,-.4),(111.2,-15.6,6.5),
                        lambda n: not n.startswith((TITLE+'stairs',TITLE+'rail',
                                                   'Chapelle • allée orientale | Schiste',
                                                   'Chapelle • nef orientale')))[0]
    ash = _sample_meshes([objects[TITLE+'parish tree']])
    assert not ash.overlap(furniture)
    print('Room:',len(inside),'moved objects clear of previous wall and planting')


def _check_gate(objects):
    masonry = _sample_meshes([objects['Perron de la grille | Gres']])
    brackets = _sample_meshes([objects['Grille de la chapelle | Fers']])
    sleeves = _sample_meshes([objects['Grille de la chapelle | Fonte']])
    for y, sign in ((-10.108,1),(-12.452,-1)):
        for z in (.216,2.384):
            a = (87.24,y,z)
            d = (0,sign,0)
            x = [mesh.ray_cast(a,d,.3)[3] for mesh in (sleeves,masonry)]
            pt = brackets.ray_cast((87.24,y+sign*.23,z),(0,-sign,0),.23)[0]
            assert pt is not None
            x.append((pt.y-y)*sign)
            assert None not in x and .03 < x[0] < .04 < x[1] < x[2]-.02, x
    print('Gate: four hinge brackets engage the masonry')


def _check_walk(objects):
    def skip(n):
        return n.startswith((SITE+'portes | ',TITLE+'outside ',TITLE+'leaf core'))
    world, names = _region(objects, (91.71,-18.31,-.11),(111.02,-12.88,3.1),skip)
    body = _sample_meshes([objects[TITLE+'stairs']])
    rails = _points(objects[TITLE+'rail.001']).reshape(142,20,3)
    posts = rails[np.ptp(rails[:,:,2],axis=1)>.55]
    assert len(posts) == 30
    for x,y,z in posts[:,:10,:].reshape(-1,3):
        q = body.ray_cast((x,y,1.1),(0,0,-1),1.15)[0]
        assert q is not None and z+.01 < q.z < z+.145, (x,y,z,q)

    start = np.array([92.22,-12.94])
    via = (start, (92.22,-17.97), (CENTER,-17.97), (CENTER,-13.22))
    turns = ((101.52,-17.97),(101.52,-15.96))
    count = 0
    for points in (via, turns):
        peak = 0.
        line = np.array(points)
        for p,q in zip(line,line[1:]):
            d = q-p
            width = np.array([-d[1],d[0]])/np.linalg.norm(d)
            for offset in np.linspace(-.255,.255,7):
                last = None
                for x,y in np.linspace(p+offset*width,q+offset*width,
                                       math.ceil(np.linalg.norm(d)/.022)+1):
                    hit, _, i, _ = world.ray_cast((x,y,1.075),(0,0,-1),1.15)
                    assert hit is not None, (x,y)
                    if last is not None:
                        peak = max(peak,abs(hit.z-last))
                    last = hit.z
                    top,_,j,_ = world.ray_cast((x,y,last+.07),(0,0,1),1.80)
                    assert top is None, (x,y,last,top,names[j])
                    count += 1
        assert peak < .215, peak

    # Keep the closed wooden panel visible. With just the door layers
    # omitted, the same straight rays must reach the room through the wall.
    panel = _sample_meshes([objects[TITLE+'leaf core']])
    for x in np.linspace(CENTER-.29,CENTER+.29,13):
        for z in np.linspace(1.02,2.71,19):
            pos, d = (x,-15.87,z), (0,1,0)
            assert panel.ray_cast(pos,d,2.8)[0] is not None
            assert world.ray_cast(pos,d,2.7)[0] is None
    print('Churchyard:',count,'walk tests, 300 post contacts, 247 door tests')


def check():
    import perimeter
    perimeter.check()
    objects = bpy.context.scene.objects
    _check_gate(objects)
    _check_room(objects)
    _check_walk(objects)
