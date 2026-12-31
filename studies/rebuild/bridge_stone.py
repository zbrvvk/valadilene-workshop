"""Repair closed stone blocks on the road bridge without moving their corners.

Apply to scene 01 after bridge, kerb, through and the final bank edits.
The separate 101 study shares several original meshes. Always copy first.
"""
from collections import Counter
import bpy
import numpy as np
from bridge import _islands
from slope import _coords as _read

BLOCKS = {
    'voûte': {'schistePont': 76, 'rivePont': 924, 'pavéPont': 52, 'bordPont': 384},
    'canal': {'voiePont': 2, 'schistePont': 2, 'rivePont': 2, 'pavéPont': 64, 'bordPont': 868},
    'culées': {'culéePont': 152},
    'chaussée': {'pavéPont': 64},
    'rive nord': {'rivePont': 25, 'bordPont': 276},
    'trottoir courbe': {'bordPont': 10},
}
OLD = 'CII · Stone · '


def _parts():
    for family, slots in BLOCKS.items():
        for material, count in slots.items():
            yield 'Pont • '+family+' | '+material, count


def _measure(obj, count):
    mesh = obj.data
    assert not obj.modifiers and not mesh.shape_keys and not mesh.has_custom_normals
    groups = [ids for ids in _islands(mesh) if len(ids) == 8]
    assert len(groups) == count, obj.name
    labels = np.full(len(mesh.vertices), -1, dtype=int)
    labels[groups] = np.arange(count)[:, None]
    faces = [f for f in mesh.polygons if labels[f.vertices[0]] >= 0]
    triangles = np.array([f.vertices[:] for f in faces])
    assert triangles.shape == (12*count, 3)
    group = labels[triangles[:,0]]
    assert (labels[triangles] == group[:,None]).all()
    assert (np.bincount(group, minlength=count) == 12).all()
    # Each island must be closed before we can use its interior as a witness.
    edges = Counter(key for face in faces for key in face.edge_keys)
    assert len(edges) == 18*count and set(edges.values()) == {2}
    points = _read(obj)
    centre = points[groups].mean(axis=1)
    a,b,c = points[triangles].transpose(1,0,2)
    signed = np.einsum('ij,ij->i',np.cross(b-a,c-a),a-centre[group])
    assert np.min(np.abs(signed)) > 1.e-12, obj.name
    return faces, signed


def build(reserve):
    objects = bpy.context.scene.objects
    edited = set()
    for name,count in _parts():
        obj = objects[name]
        assert OLD+name not in objects
        old = obj.copy()
        old.name = OLD+name
        reserve.objects.link(old)
        obj.data = obj.data.copy()
        faces, signed = _measure(obj,count)
        print(name, count, 'blocks;', (signed<0).sum(), 'inward triangles')
        for face, value in zip(faces,signed,strict=True):
            if value < 0:
                face.flip()
            face.use_smooth = False
        obj.data.update()
        edited.add(name)
    bpy.context.view_layer.update()
    check()
    return edited


def check():
    objects = bpy.context.scene.objects
    total = 0
    for name,count in _parts():
        obj,old = objects[name],objects[OLD+name]
        assert obj.data != old.data and np.array_equal(_read(obj),_read(old))
        faces,signed = _measure(obj,count)
        assert (signed>0).all() and not any(f.use_smooth for f in faces)
        assert len(obj.data.polygons) == len(old.data.polygons)
        for a,b in zip(obj.data.polygons, old.data.polygons, strict=True):
            assert sorted(a.vertices) == sorted(b.vertices) and a.material_index == b.material_index
        total += count
    print('Street bridge:',total,'closed blocks, unchanged corners and outward faces')
