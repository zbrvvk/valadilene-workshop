"""Dress the far bank after the bridge and terrain passes. World metres.

The stone and moss surfaces in this study are separate, often split at
every quad. Share a smoothing stencil across their coincident vertices.
Keep the original faces and UVs, including tiny foliage islands mixed in
with some of the stone meshes. Extend incomplete fir roots downwards and
fit existing branch geometry to the original trunks.
"""
import math

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


ROCKS = ('versant', 'chemin des sources', 'terre des rochers', 'falaise',
         'enrochement amont', 'rive nord', 'végétation des rives')
# First vertex of each stem and number of surviving ten-sided sections.
# Some uphill stems lost their lowermost sections in the source file.
STEMS = {
    'versant': [(0, 8), (9658, 8), (10923, 6), (11943, 8), (13469, 7),
                (14492, 7), (15505, 8), (16765, 8), (18463, 8), (19767, 8)],
    'chemin des sources': [(15250, 7), (16211, 8), (18105, 7), (19069, 8)],
    'culées': [(i, 8) for i in (0,1076,2152,3228,4304,5380,6456,7532,8592,9652,10712)],
    'végétation des rives': [(i, 8) for i in (0,1044,2088,3132)],
    'rive nord': [(16206 + 1100*i, 8) for i in range(9)],
}
CROWN = 'Bank · fir branches'
LAYERS = 2
DONOR = 'Sapins • vallée.851'


def _object(family, material):
    return bpy.context.scene.objects[f'Pont • {family} | {material}']


def _coords(obj):
    if obj.parent or obj.modifiers or obj.data.shape_keys:
        raise ValueError('Expected static geometry on ' + obj.name)
    p = np.empty((len(obj.data.vertices), 3), np.float32)
    obj.data.vertices.foreach_get('co', p.ravel())
    m = np.asarray(obj.matrix_basis)
    return p @ m[:3,:3].T + m[:3,3]


def _faces(obj):
    tri = np.empty((len(obj.data.loop_triangles), 3), np.int32)
    obj.data.loop_triangles.foreach_get('vertices', tri.ravel())
    return tri


def _write(obj, old, new):
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    moved = (old != new).any(axis=1)
    inv = np.asarray(obj.matrix_basis.inverted())
    co = np.empty(old.shape, np.float32)
    obj.data.vertices.foreach_get('co', co.ravel())
    co[moved] = new[moved] @ inv[:3,:3].T + inv[:3,3]
    obj.data.vertices.foreach_set('co', co.ravel())
    obj.data.update()


def _cross(xyz, tri):
    a,b,c = xyz[tri.T]
    return np.cross(b-a, c-a)


def _weather(family):
    stone, moss = [_object(family, m) for m in ('roc','mousse')]
    split = len(stone.data.vertices)
    xyz = np.vstack((_coords(stone), _coords(moss)))
    tri = np.vstack((_faces(stone), _faces(moss) + split))
    keys, group = np.unique(xyz.round(4), axis=0, return_inverse=True)
    group = group.ravel()
    faces = group[tri]
    old = _cross(xyz, tri)
    area = np.linalg.norm(old, axis=1)
    # Use only substantial rock triangles, away from the towpath and water.
    selected = ((area > .008) & (xyz[tri,0].min(axis=1) > 24)
                & (xyz[tri,1].max(axis=1) < -7) & (xyz[tri,2].max(axis=1) > -.4))
    rings = faces[selected]
    neighbors = np.zeros_like(keys)
    degree = np.zeros(len(keys))
    for k in range(3):
        np.add.at(neighbors, rings[:,k], keys[rings[:,(k+1)%3]] + keys[rings[:,(k+2)%3]])
        np.add.at(degree, rings[:,k], 2)
    active = degree >= 6
    delta = np.zeros_like(keys)
    delta[active] = .17 * (neighbors[active] / degree[active,None] - keys[active])
    delta *= np.minimum(1., .065 / np.maximum(np.linalg.norm(delta, axis=1), 1.e-9))[:,None]
    # At the pole of a rock, don't fold a narrow facet or open its tip.
    for _ in range(20):
        displaced = xyz + delta[group]
        normals = _cross(displaced, tri)
        bad = (area > 1.e-7) & ((normals * old).sum(axis=1) < .33 * area**2)
        if not bad.any():
            break
        delta[faces[bad]] = 0
    else:
        raise ValueError('Unstable cap at ' + family)
    smooth = np.zeros_like(keys)
    for k in range(3):
        np.add.at(smooth, faces[selected,k], normals[selected])
    lengths = np.linalg.norm(smooth, axis=1)
    smooth /= np.maximum(lengths, 1.e-9)[:,None]
    smooth[(lengths < .002) | ~active] = 0
    for obj, sub in ((stone, slice(0,split)), (moss,slice(split,None))):
        _write(obj, xyz[sub], displaced[sub])
        # Zero vectors retain Blender's own normals on unrelated islands.
        custom = smooth[group[sub]] @ np.asarray(obj.matrix_basis)[:3,:3]
        obj.data.normals_split_custom_set_from_vertices(custom.tolist())
        obj.data.update()
        print('Bank', obj.name, 'shared normals', int((np.linalg.norm(custom,axis=1)>.5).sum()))
        yield obj.name


def _surface():
    items = [bpy.context.scene.objects[k] for k in ('Sol.001','Sol.004')]
    items += [_object(f, mat) for f in ROCKS for mat in ('roc','mousse')]
    pts, faces = [], []
    for obj in items:
        p = _coords(obj)
        t = _faces(obj)
        # Stick to ground and rock, not small leaves sharing a moss material.
        big = np.linalg.norm(_cross(p,t),axis=1) > .008
        faces.extend((t[big] + len(pts)).tolist())
        pts.extend(p.tolist())
    return BVHTree.FromPolygons(pts, faces, all_triangles=True)


# Two truncated skirts protrude through the repaired, continuous trunks.
# Each entry gives first complete ring, preceding partial vertex count,
# expected isolated triangles and source vertex count. Keep study copies.
SKIRTS = {'chemin des sources': (15250, 18, 28, 20946),
          'versant': (10923, 32, 51, 21592)}


def _trim(obj, family):
    import bmesh
    stop, size, triangles, total = SKIRTS[family]
    if len(obj.data.vertices) != total:
        raise ValueError('Unexpected trunk topology: ' + family)
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    f = _faces(obj)
    mask = (f >= stop-size) & (f < stop)
    if mask.all(1).sum() != triangles or mask.any(1).sum() != triangles:
        raise ValueError('Branch attached to lower skirt')
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bmesh.ops.delete(bm, geom=list(bm.verts)[stop-size:stop], context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()
    assert len(obj.data.vertices) == total-size


def _roots(edit):
    ground = _surface()
    changed, axes = set(), []
    maximum, repaired = -math.inf, 0
    for family, stems in STEMS.items():
        obj = _object(family,'écorce')
        if family in SKIRTS:
            stop, size, _, total = SKIRTS[family]
            if edit:
                _trim(obj, family)
                changed.add(obj.name)
            assert len(obj.data.vertices) == total-size
            stems = [(i-size if i >= stop else i, n) for i,n in stems]
        old = _coords(obj)
        p = old.copy()
        for start, count in stems:
            trunk = p[start:start+20*count].reshape(-1,10,3)
            ring = trunk[0]
            if np.ptp(ring[:,2]) > .1 or ring[:,0].mean() < 25 or ring[:,1].mean() > -10:
                raise ValueError('Unexpected fir base in ' + obj.name)
            samples = [ring.mean(axis=0)] + [a + t*(b-a) for a,b in zip(ring,np.roll(ring,1,axis=0))
                                             for t in (0,.25,.50,.75)]
            hits = [ground.ray_cast((x,y,25), (0,0,-1), 35)[0] for x,y,z in samples]
            if any(h is None for h in hits):
                raise ValueError('No ground under ' + obj.name)
            gap = max(p[2]-hit.z for p,hit in zip(samples,hits))
            maximum = max(gap, maximum)
            if gap > .001:
                if not edit or gap > 6:
                    raise ValueError(f'Fir base {obj.name} at {start}: {gap:.4f} m')
                ring[:,2] -= gap + .045
                changed.add(obj.name)
                repaired += 1
            # Centre line through the joints, keeping the pre-existing bend.
            centers = trunk.mean(axis=1)
            axis = np.vstack([centers[:1], (centers[1:-1:2]+centers[2:-1:2])*.5, centers[-1:]])
            if np.diff(axis[:,2]).min() < .3:
                raise ValueError('Unordered trunk rings')
            axes.append(axis)
        if edit and obj.name in changed:
            _write(obj,old,p)
    print('Bank firs', len(axes), 'root repairs', repaired, 'max gap (m)', round(maximum,5))
    return changed, axes


def _branches(axes):
    source = bpy.context.scene.objects[DONOR]
    v = _coords(source)
    mesh = source.data
    # Drop the donor's eight trunk faces. Each bough consists of one
    # woody triangle and twenty shorter, overlapping needle sprays.
    if v.shape != (4812,3) or len(mesh.polygons) != 1604:
        raise ValueError('Unexpected branch topology')
    twigs = v[24:].reshape(76,63,3)
    base, tip = v[:,2].min(), v[:,2].max()
    z = (twigs[:,:,2] - base) / (tip-base)
    anchor = (twigs[:,0,:2] + twigs[:,1,:2]) * .5
    local = twigs[:,:,:2] - anchor[:,None,:]
    chunks = []
    for i, axis in enumerate(axes * LAYERS):
        layer = i // len(axes)
        height = axis[-1,2] - axis[0,2]
        length = min(height * (.83 - .26*layer), 7.3 - 2.3*layer + .65*math.sin(i*3.05))
        # Smaller crowns on the densely planted foreground shelf.
        width = min(1.56 - .41*layer, .24*length) * (.98 + .10*math.sin(i*1.445))
        angle = i*2.39996
        s,c = math.sin(angle), math.cos(angle)
        xy = local @ np.array([[c,s],[-s,c]]) * (width / 2.98)
        xy *= (1. + z[:,0,None,None]**2 * (.75 + .30*layer))
        branch = np.empty_like(twigs)
        branch[:,:,2] = axis[-1,2] + (.0 if layer else .03) + (z-1)*length
        for d in range(2):
            branch[:,:,d] = xy[:,:,d] + np.interp(branch[:,:,2], axis[:,2], axis[:,d])
        chunks.append(branch.reshape(-1,3))
    points = np.concatenate(chunks).astype(np.float32)
    faces = np.arange(len(points),dtype=np.int32).reshape(-1,3)
    data = bpy.data.meshes.new(CROWN)
    data.from_pydata(points.tolist(), [], faces.tolist())
    for mat in mesh.materials:
        data.materials.append(mat)
    slots = np.empty(len(mesh.polygons),np.int32)
    mesh.polygons.foreach_get('material_index', slots)
    data.polygons.foreach_set('material_index', np.tile(slots[8:],len(axes)*LAYERS))
    data.update()
    obj = bpy.data.objects.new(CROWN, data)
    obj.color = source.color
    for coll in _object('culées','écorce').users_collection:
        coll.objects.link(obj)



def _boulders(xyz, tri):
    # Original stone and moss faces use different vertices at every seam.
    keys, group = np.unique(xyz.round(4), axis=0, return_inverse=True)
    face = group.ravel()[tri]
    label = np.arange(len(keys))
    while True:
        old = label.copy()
        np.minimum.at(label, face, label[face].min(axis=1)[:,None])
        label = label[label]
        if np.array_equal(old, label):
            break
    ids = label[face[:,0]]
    mask = np.zeros(len(tri), dtype=bool)
    for i in np.flatnonzero(np.bincount(ids) >= 200):
        p = xyz[tri[ids == i]].reshape(-1,3)
        x,y,z = p.min(axis=0)
        X,Y,Z = p.max(axis=0)
        if x > 23.9 and -27 < y < Y < -11.8 and .5 < Z < 3.8 and z < 0:
            mask |= ids == i
    return mask

STONE = 'Bank · weathered schist'
BANK = ('végétation des rives', 'enrochement amont', 'rive nord', 'falaise')


def _schist():
    """Continuous stone grain in world metres across the split material slots."""
    mat = bpy.data.materials.new(STONE)
    mat.use_nodes = True
    mat.diffuse_color = (.053, .056, .049, 1)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    surface = nodes.get('Principled BSDF')
    surface.inputs['Roughness'].default_value = .78
    surface.inputs['Specular IOR Level'].default_value = .17
    world = nodes.new('ShaderNodeNewGeometry')
    world.location = (-1020, 80)
    def noise(y, scale):
        node = nodes.new('ShaderNodeTexNoise')
        node.location = (-780, y)
        node.inputs['Scale'].default_value = scale
        node.inputs['Detail'].default_value = 5
        node.inputs['Roughness'].default_value = .65
        links.new(world.outputs['Position'], node.inputs['Vector'])
        return node.outputs['Fac']
    grain = nodes.new('ShaderNodeValToRGB')
    grain.location = (-510, 160)
    dark, pale = grain.color_ramp.elements
    dark.position, dark.color = .30, (.019, .021, .023, 1)
    pale.position, pale.color = .69, (.102, .105, .087, 1)
    grain.color_ramp.elements.new(.52).color = mat.diffuse_color
    links.new(noise(180, 2.6), grain.inputs[0])
    links.new(grain.outputs[0], surface.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-470, -170)
    bump.inputs['Strength'].default_value = .40
    bump.inputs['Distance'].default_value = .025
    links.new(noise(-300, 21.), bump.inputs['Height'])
    links.new(bump.outputs['Normal'], surface.inputs['Normal'])
    return mat


def _bank_material(edit):
    # Only complete boulders at the bridge end. Exclude leaves mixed into
    # the same meshes and the small stones on the upstream bank.
    material = _schist() if edit else bpy.data.materials[STONE]
    chosen = {}
    for family in BANK:
        rock, moss = (_object(family, name) for name in ('roc','mousse'))
        a,b = _faces(rock), _faces(moss)
        p,q = _coords(rock), _coords(moss)
        pick = _boulders(np.vstack((p,q)), np.vstack((a,b+len(p))))
        chosen[rock] = pick[:len(a)]
        chosen[moss] = pick[len(a):]
    # The later study already joined a few of the split islands.
    for family in ('végétation des rives', 'enrochement amont', 'rive', 'falaise'):
        obj = bpy.context.scene.objects.get('XCI • Rocs | ' + family)
        if obj:
            chosen[obj] = np.ones(len(obj.data.polygons), dtype=bool)
    for obj, pick in chosen.items():
        if not pick.any() or len(pick) != len(obj.data.polygons):
            raise ValueError('Unexpected bank topology on ' + obj.name)
        if edit:
            if obj.data.users > 1:
                obj.data = obj.data.copy()
            obj.data.materials.append(material)
            obj.data.polygons.foreach_set('material_index', pick.astype(np.int32))
            obj.data.update()
        assert len(obj.data.materials) == 2 and obj.data.materials[1] == material
        index = np.empty(len(pick), np.int32)
        obj.data.polygons.foreach_get('material_index', index)
        assert np.array_equal(index, pick)
    print('Bank schist triangles:', sum(int(mask.sum()) for mask in chosen.values()))
    return {obj.name for obj in chosen}


def check():
    _bank_material(False)
    for family in ROCKS:
        for mat in ('roc','mousse'):
            if not _object(family,mat).data.has_custom_normals:
                raise ValueError('Missing bank normals')
    _, axes = _roots(False)
    obj = bpy.context.scene.objects[CROWN]
    axes *= LAYERS
    points = _coords(obj).reshape(len(axes),76,63,3)
    if len(obj.data.polygons) != len(axes)*1596:
        raise ValueError('Missing fir branches')
    biggest = 0
    for group,axis in zip(points,axes):
        mid = group[:,:2].mean(axis=1)
        centers = np.column_stack([np.interp(mid[:,2],axis[:,2],axis[:,d]) for d in range(2)])
        biggest = max(biggest,np.linalg.norm(mid[:,:2]-centers,axis=1).max())
    if biggest > .001:
        raise ValueError('Branch detached from the stem')
    print('Bank boughs',len(axes)*76,'max axis error (m)',round(biggest,7))


def build():
    if CROWN in bpy.data.objects:
        raise ValueError('Run once after the bridge pass')
    changed = {name for family in ROCKS for name in _weather(family)}
    changed.update(_bank_material(True))
    roots, axes = _roots(True)
    _branches(axes)
    bpy.context.view_layer.update()
    check()
    return changed | roots
