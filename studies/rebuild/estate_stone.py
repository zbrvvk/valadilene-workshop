"""Repair the solid blocks on the walks that meet at the fountain.

Run on CVI in scene 01. Keep the original meshes on the hidden street
reserve, including the earlier winding and smooth flags. The world-space
test is limited to small, closed eight-corner solids. Flat shading keeps
the side normals from pulling the lighting across a level paving face.
"""
import bpy
import numpy as np

from bridge_stone import _measure
from slope import _coords

OLD = 'CVI · '
PARTS = {
    'Manoir • allée | pavageM': 456,
    'Manoir • allée | terreM': 1,
    'Manoir • allée | socle': 46,
    'Manoir • allée | marchesM': 46,
    'Manoir • allée | pierreM': 46,
    'Manoir • pavés | pavageCour': 389,
    'Manoir • pavés | pavageGrès': 130,
    'Manoir • pavés | pavageFoncé': 108,
    'Cour • Réverbères | marbre': 20,
    'Cour • Réverbères | grisC': 10,
    'Cour • Parterres | marbre': 10,
    'Cour • Bassin octogonal | marbre': 24,
    'Cour • Bassin octogonal | grisC': 16,
    'Cour • Bassin octogonal | font': 16,
    'Cour • Bassin octogonal | pavage': 1,
    'Manoir • VIII | Dalles de cour': 81,
    'Manoir • VIII | Pavé lessivé': 69,
    'Manoir • VIII | Pierre humide': 23,
    'Jardin ouest | pavage': 19,
    'Jardin ouest | dalleV': 20,
    'Jardin ouest | marbre': 20,
    'Parvis • perron | roadS': 9,
    'Parvis • perron | kerbS': 8,
    'Parvis • terrasse | kerbS': 28,
}

# Eight lower corners, eight on the bevel and one crown vertex.
# These open-bottom stones have a different construction. Leave the
# crown smooth but stop the sides contributing to its corner normals.
CAPS = {
    'Bancs et parterres • dalle moussue':107,
    'Bancs et parterres • ardoise':122,
    'Bancs et parterres • arase mouillée':113,
    'Allée de la verrière • dalle moussue':143,
    'Allée de la verrière • ardoise':67,
    'Allée de la verrière • arase mouillée':65,
}


def skirts(obj,count):
    from bridge import _islands
    groups = [g for g in _islands(obj.data) if len(g)==17]
    assert len(groups)==count, obj.name
    mesh = obj.data
    z = _coords(obj)[:,2]
    labels = np.full(len(z),-1,dtype=int)
    labels[groups] = np.arange(count)[:,None]
    bottom = set()
    for group in groups:
        order = np.array(group)[np.argsort(z[group])]
        assert z[order[8]]>z[order[7]]
        bottom.update(order[:8])
    sides = []
    heads = []
    for face in mesh.polygons:
        i = labels[face.vertices[0]]
        if i<0:
            continue
        assert len(face.vertices)==3 and all(labels[j]==i for j in face.vertices)
        if any(v in bottom for v in face.vertices):
            sides.append(face)
        else:
            heads.append(i)
    assert len(sides)==16*count and (np.bincount(heads,minlength=count)==8).all()
    return sides


def caps(town,reserve,edit):
    for name,count in CAPS.items():
        obj = town.objects[name]
        if edit:
            assert OLD+name not in bpy.data.objects
            before = obj.copy()
            before.name = OLD+name
            reserve.objects.link(before)
            obj.data = obj.data.copy()
            for face in skirts(obj,count):
                face.use_smooth = False
            obj.data.update()
        else:
            old = town.objects[OLD+name]
            assert obj.data!=old.data and np.array_equal(_coords(old),_coords(obj))
            sides = {face.index for face in skirts(obj,count)}
            for a,b in zip(obj.data.polygons,old.data.polygons,strict=True):
                assert tuple(a.vertices)==tuple(b.vertices) and a.material_index==b.material_index
                assert a.use_smooth==(b.use_smooth and a.index not in sides)
    if not edit:
        print('Estate paths:',sum(CAPS.values()),'bevelled stones with separate side shading')


def build(town, reserve):
    caps(town,reserve,True)
    for name,count in PARTS.items():
        obj = town.objects[name]
        assert obj.visible_get() and not obj.hide_render and not obj.parent, name
        assert OLD+name not in bpy.data.objects
        before = obj.copy()
        before.name = OLD+name
        reserve.objects.link(before)
        obj.data = obj.data.copy()
        faces, signed = _measure(obj,count)
        assert len(faces)==12*count
        for face,value in zip(faces,signed,strict=True):
            if value<0:
                face.flip()
            face.use_smooth = False
        obj.data.update()
    bpy.context.view_layer.update()


def check(town):
    caps(town,None,False)
    flips = 0
    for name,count in PARTS.items():
        obj,old = town.objects[name], town.objects[OLD+name]
        assert obj.visible_get() and not old.visible_get()
        assert obj.data!=old.data and np.array_equal(_coords(obj),_coords(old))
        faces,new = _measure(obj,count)
        source,prior = _measure(old,count)
        assert np.all(new>0) and not any(f.use_smooth for f in faces)
        flips += int((prior<0).sum())
        # Match UVs by face and vertex, as a winding change reorders loops.
        mesh,ref = obj.data,old.data
        assert mesh.uv_layers.keys()==ref.uv_layers.keys()
        assert list(mesh.materials)==list(ref.materials)
        for a,b in zip(faces,source,strict=True):
            assert a.material_index==b.material_index and sorted(a.vertices)==sorted(b.vertices)
            for uv in mesh.uv_layers:
                other = ref.uv_layers[uv.name]
                src = {v:other.data[i].uv[:] for v,i in zip(b.vertices,b.loop_indices)}
                assert all(uv.data[i].uv[:]==src[v] for v,i in zip(a.vertices,a.loop_indices))
    print('Estate walks:',sum(PARTS.values()),'solid blocks,',flips,
          'faces turned outwards, unchanged positions and UVs',flush=True)
