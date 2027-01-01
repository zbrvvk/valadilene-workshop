"""Finish the mill parapet after spillway.build.

The PC opening at 00:01:49 shows ironwork running to the right border.
Repeat the existing quay bay up to that line of sight. The number of
bays follows the model's post spacing, not an observed count in the film.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


IRON = 'Passerelle • rive ouest | fonteV'
SOURCES = [IRON, 'Passerelle • rive ouest | cuivreV',
           'Rivière • relief | canon', 'Rivière • relief | acier',
           'Rivière • relief | patine']
DECK = 'Passerelle • rive ouest | cobble'
BANK = 'Mill · West bank return'
OLD = 'Source · West bank standards'
EXTENSION = 'Mill · Quay ironwork'
EXTRA = 8
FIRST, STRIDE = 4472, 366
BAY = FIRST + 72  # rail, curved members and the one post at the far end
FOOT = FIRST + STRIDE - BAY


def _point(o, i):
    return o.matrix_basis @ o.data.vertices[i].co


def _ring(o, i):
    return [_point(o, j) for j in range(i, i+12)]


def _center(points):
    return sum(points, Vector())/len(points)


def _tree(o):
    return BVHTree.FromPolygons([o.matrix_basis @ v.co for v in o.data.vertices],
                               [tuple(f.vertices) for f in o.data.polygons])


def _height(tree, p):
    hit = tree.ray_cast((p.x, p.y, .2), (0, 0, -1), 1)[0]
    if hit is None:
        raise ValueError(f'Unsupported quay standard at {p.x:.4f}, {p.y:.4f}')
    return hit.z


def _pitch(o):
    start = _center(_ring(o, FIRST))
    end = _center(_ring(o, FIRST+6*STRIDE))
    step = (end-start)/6
    step.z = 0
    assert abs(step.length-6.5/6) < .00001 and -.075 < step.x < -.072
    return start, step


def _template(objects):
    """Include the independent copper caps, collars, feet and patina."""
    anchor = _center(_ring(objects[IRON], FIRST+STRIDE))
    points, faces, style = [], [], []
    for slot, key in enumerate(SOURCES):
        obj = objects[key]
        # Two meshes also contain collars at the mill door. CXVIII
        # gives those a second finish. Every quay face must keep slot zero.
        assert not obj.modifiers and not obj.parent
        if len(obj.data.materials) != 1:
            assert slot in (2, 3) and len(obj.data.materials) == 2
            assert obj.data.materials[1].name.startswith('CXVIII · Portail / ')
        if key == IRON:
            indices = list(range(BAY, BAY+STRIDE))
        else:
            m = obj.matrix_basis
            indices = [v.index for v in obj.data.vertices
                       if ((m @ v.co).xy-anchor.xy).length < .15]
        # Public and local sources tessellate the finial differently.
        assert len(indices) in ((366,), (42, 60), (16,), (40,), (16,))[slot], key
        remap = {i: len(points)+j for j, i in enumerate(indices)}
        points.extend(_point(obj, i) for i in indices)
        for poly in obj.data.polygons:
            ring = tuple(poly.vertices)
            if any(i in remap for i in ring):
                assert poly.material_index == 0, key
                assert all(i in remap for i in ring), key
                faces.append(tuple(remap[i] for i in ring))
                style.append((slot, poly.use_smooth))
    assert set(range(len(points))) == {i for f in faces for i in f}
    return points, faces, style


def _seat(obj, deck, reserve):
    # Some sources leave the bottom rings at 0, seven millimetres above
    # the paving. Extend only those rings, keeping the caps at their datum.
    old = obj.copy()
    old.name = OLD
    reserve.objects.link(old)
    obj.data = obj.data.copy()
    inv = obj.matrix_basis.inverted()
    for j in range(7):
        start = FIRST+j*STRIDE
        for i, p in enumerate(_ring(obj, start), start):
            level = _height(deck, p)-.0008
            assert -.00001 < p.z-level < .008
            if p.z > level+.00001:
                p.z = level
                obj.data.vertices[i].co = inv @ p
    obj.data.update()


def _project(study, points):
    # Use the 4:3 raster, including the original top and bottom bars.
    cam = study.objects['Street · Two crossings']
    tl, br = [cam.data.view_frame(scene=study)[i] for i in (3, 1)]
    inv = cam.matrix_basis.inverted()
    result = []
    for p in points:
        v = inv @ p
        assert v.z < 0
        v *= tl.z/v.z
        result.append((800*(v.x-tl.x)/(br.x-tl.x), 600*(tl.y-v.y)/(tl.y-br.y)))
    left, end = result
    assert abs(left[0]-647) < 15 and abs(left[1]-300) < 15
    assert 800 <= end[0] < 814 and abs(end[1]-355) < 15
    print('Quay ends in 800 x 600:', [tuple(round(c, 1) for c in p) for p in result])


def check():
    objects = bpy.context.scene.objects
    source, old, obj = (objects[k] for k in (IRON, OLD, EXTENSION))
    deck, bank = (_tree(objects[k]) for k in (DECK, BANK))
    first, step = _pitch(source)
    assert all(c.hide_render and c.hide_viewport for c in old.users_collection)
    assert obj.visible_get() and not obj.hide_render
    assert list(obj.data.materials) == [objects[k].data.materials[0] for k in SOURCES]
    points, faces, style = _template(objects)
    size, count = len(points), len(faces)
    assert len(obj.data.vertices) == EXTRA*size
    assert len(obj.data.polygons) == EXTRA*count
    for j in range(EXTRA):
        for i, p in enumerate(points):
            assert (_point(obj, size*j+i)-p-step*(6+j)).length < .00002
        for i, face in enumerate(faces):
            poly = obj.data.polygons[count*j+i]
            assert tuple(poly.vertices) == tuple(k+j*size for k in face)
            assert (poly.material_index, poly.use_smooth) == style[i]

    centers = []
    for j in range(7+EXTRA):
        ring = (_ring(source, FIRST+j*STRIDE) if j < 7
                else _ring(obj, (j-7)*size+FOOT))
        p = _center(ring)
        centers.append(p)
        assert (p-first-step*j).length < .00003
        middle = [(a+b)/2 for a, b in zip(ring, ring[1:]+ring[:1])]
        for q in ring + middle + [p]:
            assert abs(_height(deck, q)-q.z-.0008) < .00001
            assert abs(_height(bank, q)-_point(objects[DECK], 0).z-.005) < .00001
    # Stop before the street abutment at y=-21.4.
    assert -.56 < centers[-1].y+21.4 < -.49
    study = bpy.data.scenes.get('08 · Grand-Rue · street level')
    if study is not None:
        _project(study, [Vector((c.x, c.y, 1.08)) for c in (centers[0], centers[-1])])
    print('West quay:', len(centers), 'standards,', 25*len(centers), 'bearing samples')


def build(reserve):
    objects = bpy.context.scene.objects
    source = objects[IRON]
    _seat(source, _tree(objects[DECK]), reserve)
    first, step = _pitch(source)
    points, faces, style = _template(objects)
    mesh = bpy.data.meshes.new(EXTENSION)
    mesh.from_pydata([p-first+step*j for j in range(EXTRA) for p in points], [],
                     [tuple(i+j*len(points) for i in f) for j in range(EXTRA) for f in faces])
    for key in SOURCES:
        mesh.materials.append(objects[key].data.materials[0])
    for poly, (slot, smooth) in zip(mesh.polygons, style*EXTRA):
        poly.material_index = slot
        poly.use_smooth = smooth
    mesh.update()
    obj = bpy.data.objects.new(EXTENSION, mesh)
    obj.location = first+6*step
    obj.color = source.color
    for c in source.users_collection:
        c.objects.link(obj)
    bpy.context.view_layer.update()
    check()
    return {IRON, EXTENSION}
