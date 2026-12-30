"""A local treatment for the first stone bridge in views 101, 102 and 173."""
import bpy
from mathutils import Vector
from collections import Counter
import numpy as np


def road_surface(scene):
    obj = scene.objects['Pont • voûte | voiePont']
    parent = obj.data.materials[0]
    assert parent.name == 'viaduc • 131 voiePont'
    mat = parent.copy()
    mat.name = 'Canal · Stone courses · 102'
    obj.data.materials[0] = mat
    tree = mat.node_tree
    p = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    surface = p.inputs['Base Color'].links[0].from_socket
    normal = p.inputs['Normal'].links[0].from_socket

    def add(kind, x, y):
        n = tree.nodes.new('ShaderNode' + kind)
        n.location = x, y
        return n

    def link(output, n, i):
        tree.links.new(output, n.inputs[i])

    # The long axis of the road is X. The return view shows worn transverse joints.
    coords = add('NewGeometry', -1680, -690).outputs['Position']
    noise = add('TexNoise', -1420, -860)
    noise.inputs['Scale'].default_value = 4.7
    noise.inputs['Detail'].default_value = 6.5
    noise.inputs['Roughness'].default_value = 0.63
    link(coords, noise, 'Vector')
    offset = add('VectorMath', -1170, -865)
    offset.operation = 'SCALE'
    offset.inputs['Scale'].default_value = 0.074
    link(noise.outputs['Color'], offset, 0)
    add_warp = add('VectorMath', -925, -810)
    add_warp.operation = 'ADD'
    link(coords, add_warp, 0)
    link(offset.outputs['Vector'], add_warp, 1)
    axes = add('SeparateXYZ', -700, -780)
    link(add_warp.outputs[0], axes, 0)
    course = add('CombineXYZ', -480, -780)
    link(axes.outputs['Y'], course, 'X')
    link(axes.outputs['X'], course, 'Y')
    blocks = add('TexBrick', -225, -800)
    blocks.offset = 0.5
    blocks.offset_frequency = 2
    link(course.outputs[0], blocks, 'Vector')
    blocks.inputs['Scale'].default_value = 1.0
    blocks.inputs['Color1'].default_value = (0.32, 0.305, 0.26, 1)
    blocks.inputs['Color2'].default_value = (0.54, 0.505, 0.43, 1)
    blocks.inputs['Mortar'].default_value = (0.12, 0.10, 0.08, 1)
    blocks.inputs['Mortar Size'].default_value = 0.0085
    blocks.inputs['Mortar Smooth'].default_value = 0.94
    blocks.inputs['Brick Width'].default_value = 0.445
    blocks.inputs['Row Height'].default_value = 0.214
    stone = add('MixRGB', 20, -390)
    stone.blend_type = 'MULTIPLY'
    stone.inputs[0].default_value = 0.97
    link(surface, stone, 1)
    link(blocks.outputs['Color'], stone, 2)
    joints = add('Bump', 30, -780)
    joints.invert = True
    joints.inputs['Strength'].default_value = 0.40
    joints.inputs['Distance'].default_value = 0.0065
    link(blocks.outputs['Fac'], joints, 'Height')
    link(normal, joints, 'Normal')
    p.location = 340, 140
    next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL').location = 720, 140
    link(joints.outputs['Normal'], p, 'Normal')
    link(stone.outputs['Color'], p, 'Base Color')
    p.inputs['Roughness'].default_value = 0.57


def settle(scene, edit):
    """Lower each separate triangle until its lowest clearance is 0.02 mm."""
    deck = scene.objects['Pont • voûte | voiePont']
    ribbon = np.array([deck.matrix_world @ v.co for v in deck.data.vertices])
    assert ribbon.shape == (312, 3)
    strips = ribbon.reshape(-1, 4, 3)
    assert np.allclose(strips[:-1, 1:3], strips[1:, [0, 3]], atol=1e-6)
    assert np.allclose(strips[:, [0, 1], 2], strips[:, [3, 2], 2], atol=1e-6)
    profile = np.vstack([strips[:, 0], strips[-1, 1]])
    x, z = profile[:, 0], profile[:, 2]
    assert np.all(np.diff(x) > 0)

    def clearance(triangle):
        # Both surfaces are linear inside each strip. A minimum occurs at a
        # triangle corner or where an edge crosses a boundary between strips.
        samples = list(triangle)
        for a, b in zip(triangle, np.roll(triangle, -1, axis=0)):
            if a[0] > b[0]:
                a, b = b, a
            for cut in x[(x > a[0]) & (x < b[0])]:
                samples.append(a + (b-a)*((cut-a[0])/(b[0]-a[0])))
        q = np.array(samples)
        assert q[:, 0].min() >= x[0] and q[:, 0].max() <= x[-1]
        assert q[:, 1].min() >= ribbon[:, 1].min() and q[:, 1].max() <= ribbon[:, 1].max()
        return np.min(q[:, 2] - np.interp(q[:, 0], x, z))

    gaps = []
    for label in ('mousse', 'écorce', 'rouillePont'):
        ob = scene.objects['Pont • chaussée | ' + label]
        local = ob.matrix_world.inverted().to_3x3()
        used = set()
        for face in ob.data.polygons:
            assert len(face.vertices) == 3 and not used.intersection(face.vertices)
            used.update(face.vertices)
            vertices = [ob.data.vertices[i] for i in face.vertices]
            position = np.array([ob.matrix_world @ v.co for v in vertices])
            gap = clearance(position)
            gaps.append(gap)
            if edit:
                assert 0.007 < gap < 0.011
                delta = local @ Vector((0, 0, 0.00002 - gap))
                for v in vertices:
                    v.co += delta
                current = np.array([ob.matrix_world @ v.co for v in vertices])
                assert abs(clearance(current) - 0.00002) < 1e-6
                assert np.allclose(current[:, :2], position[:, :2], rtol=0, atol=1e-6)
        assert len(used) == len(ob.data.vertices)
        if edit:
            ob.data.update()
    assert len(gaps) == 107
    print('CLEARANCE mm', len(gaps), round(min(gaps)*1000, 5), round(max(gaps)*1000, 5))
    return np.array(gaps)


STONE = ('voûte | rivePont', 'voûte | bordPont', 'voûte | pavéPont', 'voûte | schistePont',
         'canal | voiePont', 'canal | bordPont', 'canal | pavéPont', 'rive nord | bordPont',
         'chaussée | pavéPont', 'trottoir courbe | pavéPont', 'escalier | schistePont',
         'escalier | bordPont')


def faces(scene, edit):
    """Treat only closed stone blocks made from twelve triangles."""
    count = flipped = 0
    for label in STONE:
        obj = scene.objects['Pont • ' + label]
        mesh = obj.data
        assert mesh.users == 1
        adjacency = {}
        for face in mesh.polygons:
            for v in face.vertices:
                adjacency.setdefault(v, []).append(face.index)
        groups = {}
        unseen = set(adjacency)
        while unseen:
            first = unseen.pop()
            verts, polygons, todo = {first}, set(), [first]
            while todo:
                for i in adjacency[todo.pop()]:
                    if i in polygons:
                        continue
                    polygons.add(i)
                    for v in mesh.polygons[i].vertices:
                        if v not in verts:
                            verts.add(v)
                            todo.append(v)
                            unseen.remove(v)
            groups[len(verts), len(polygons)] = 1 + groups.get((len(verts), len(polygons)), 0)
            if (len(verts), len(polygons)) != (8, 12):
                continue
            block = [mesh.polygons[i] for i in sorted(polygons)]
            if not all(len(f.vertices) == 3 for f in block):
                continue
            edges = Counter(k for f in block for k in f.edge_keys)
            if len(edges) != 18 or set(edges.values()) != {2}:
                continue
            positions = [mesh.vertices[v].co.copy() for v in verts]
            center = sum(positions, Vector()) / 8
            if any(f.area < 1e-10 or abs(f.normal.dot(f.center-center)) < 1e-6 for f in block):
                continue
            # A face of a convex block has all eight vertices on one side.
            if any(min(f.normal.dot(v-f.center) for v in positions) < -1e-5 and
                   max(f.normal.dot(v-f.center) for v in positions) > 1e-5 for f in block):
                continue
            count += 1
            for f in block:
                if f.normal.dot(f.center-center) < 0:
                    flipped += 1
                    if edit:
                        f.flip()
                if edit:
                    f.use_smooth = False
                else:
                    assert not f.use_smooth
        if edit:
            mesh.update()
        print('STONE', label, groups, count, flipped)
    return count, flipped


def apply(scene):
    settle(scene, True)
    assert np.max(np.abs(settle(scene, False) - 0.00002)) < 1e-6
    n, changed = faces(scene, True)
    assert n > 0 and faces(scene, False) == (n, 0)
    road_surface(scene)
    tuck(scene)

BANK = ('schiste', 'roche humide', 'lit de rivière', 'pin 1', 'gneiss', 'granit',
        'tourbe', 'pâturages', 'bruyère', 'pierre de taille')


def tuck(scene):
    """Keep the original terrain behind the visible wall. The wall is not moved."""
    wall = scene.objects['Pont • rive nord | bordPont']
    lip = np.array([wall.matrix_world @ v.co for v in wall.data.vertices])
    row = lip[(lip[:, 0] > 27.65) & (lip[:, 2] < -1)]
    print('WALL', row.shape, row.min(0), row.max(0))
    assert len(row) and abs(row[:, 0].max() - 27.686) < 0.002
    # In 102, the old rocky bank projects through the dressed masonry at the
    # waterline. Fade to zero before the end of the wall and below the water.
    def weight(value, lo, hi):
        t = min(1.0, max(0.0, (value-lo)/(hi-lo)))
        return t*t*(3-2*t)

    total = 0
    for label in BANK:
        obj = scene.objects['Relief • pont et berges | ' + label]
        assert obj.data.users == 1
        verts = obj.data.vertices
        inv = obj.matrix_world.to_3x3().inverted()
        changed = []
        previous = {}
        for v in verts:
            x, y, z = obj.matrix_world @ v.co
            if not (27.57 < x < 29.5 and -5.3 < y < 10.36 and -4.20 < z < -0.02):
                continue
            along = weight(y, -5.3, -4.65) * weight(y, 10.36, 9.55)
            falloff = weight(z, -4.20, -3.40) * weight(z, -0.02, -0.70)
            run = max(0.0, x - 27.57)
            inset = 0.84 * run * weight(x, 29.5, 28.30)
            if inset * along * falloff > 0.00005:
                previous[v.index] = v.co.copy()
                changed.append(inset * along * falloff)
                v.co += inv @ Vector((-changed[-1], 0, 0))
        if not changed:
            continue
        def normal(a,b,c):
            return (b-a).cross(c-a)
        dots = []
        for f in obj.data.polygons:
            if not any(i in previous for i in f.vertices):
                continue
            old = normal(*(previous.get(i,verts[i].co) for i in f.vertices))
            after = normal(*(verts[i].co for i in f.vertices))
            if old.length > 1e-10:
                assert after.length > 1e-10
                dots.append(old.normalized().dot(after.normalized()))
        assert min(dots, default=1) > 0.40 and max(changed) < 0.59
        print('TUCK', label, len(changed), max(changed), min(dots, default=1), sum(d<0 for d in dots))
        obj.data.update()
        total += len(changed)
    print('ADJUSTED', total)
