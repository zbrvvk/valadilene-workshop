"""Folded leaves growing directly from the existing manor hedge meshes."""
import bpy
import numpy as np

BUSH = '183 · Manoir • jardin • bosquets | '
GROWTH = '183 · Manoir • new growth'
TYPES = ('oliveM', 'feuilleM', 'ombreM', 'aiguillesDuParc')


def unit(v):
    return v / np.maximum(1.e-9, np.linalg.norm(v, axis=1, keepdims=True))


def scatter(obj, count, rng):
    mesh = obj.data
    matrix = np.array(obj.matrix_basis)
    points = np.array([v.co[:] for v in mesh.vertices]) @ matrix[:3,:3].T + matrix[:3,3]
    faces = np.array([tri.vertices[:] for tri in mesh.loop_triangles])
    corners = points[faces]
    p, q, r = corners.transpose(1,0,2)
    cross = np.cross(q-p, r-p)
    area = np.linalg.norm(cross, axis=1)
    draw = rng.choice(len(faces), size=count, p=area/area.sum())
    bary = rng.dirichlet([1.,1.,1.], size=count)
    root = (corners[draw]*bary[:,:,None]).sum(axis=1)
    # The coarse crown may have inward normals. Grow on both sides of
    # the merged surfaces, with a downward tip on the lowest branches.
    normal = unit(cross[draw])
    forward = unit(rng.normal(size=root.shape) + normal*rng.uniform(-2,2,(count,1))
                   + (0,0,-.32))
    across = unit(np.cross(forward, rng.normal(size=root.shape)))
    curl = np.cross(forward, across)
    length = rng.uniform(.061,.135,(count,1))
    mid = root + .5*length*forward
    side = length*rng.uniform(.19,.37,(count,1))*across
    ridge = mid + length*.115*curl
    tip = root + length*(forward - .14*curl + (0,0,-.16))
    leaf = np.stack([root, mid+side, ridge, mid-side, tip], axis=1)
    # Stay off the cobbles, retain the original 90 cm walking strip.
    mask = (leaf[:,:,1].min(1)>-79.025) & (leaf[:,:,2].min(1)>.038)
    return leaf[mask]


def build(town):
    rng = np.random.default_rng(183040)
    clumps = [town.objects[BUSH+k] for k in TYPES]
    shapes = [scatter(o,n,rng) for o,n in zip(clumps,(12500,12500,9000,6000))]
    verts = np.concatenate(shapes)
    count = len(verts)
    pattern = np.array([[0,1,2],[0,2,3],[2,1,4],[3,2,4]])
    faces = pattern[None,:,:]+np.arange(count)[:,None,None]*5
    mesh = bpy.data.meshes.new(GROWTH)
    mesh.from_pydata(verts.reshape(-1,3).tolist(),[],faces.reshape(-1,3).tolist())
    for obj in clumps:
        mesh.materials.append(obj.data.materials[0])
    slots = rng.choice(len(clumps), size=count, p=[.34,.34,.12,.2])
    mesh.polygons.foreach_set('material_index',np.repeat(slots,4).astype(np.int32))
    mesh.update()
    obj = bpy.data.objects.new(GROWTH, mesh)
    for scene in clumps[0].users_scene:
        scene.collection.objects.link(obj)
    obj.color = clumps[0].color
    obj['leaf_count'] = count
    verify(town)


def verify(town):
    obj = town.objects[GROWTH]
    total = obj['leaf_count']
    assert 30000 < total <= 40000
    assert len(obj.data.vertices)==total*5 and len(obj.data.polygons)==total*4
    assert set(obj.users_scene)==set(town.objects[BUSH+TYPES[0]].users_scene)
    assert min(v.co.y for v in obj.data.vertices)>-79.026
    assert min(v.co.z for v in obj.data.vertices)>.037
    print('Rear hedge:', total, 'folded leaves')
