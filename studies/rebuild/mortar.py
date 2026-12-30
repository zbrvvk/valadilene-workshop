"""Bed the two wall returns without changing the existing courses.

The dark horizontal recesses in 173 continue to the river pier. In the
model nine of these joints were open to the garden. Use the mortar from
the adjacent gate masonry, recessed behind both stone and brick. All
dimensions are fits to the model, not measurements of the original scene.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from turn import _coords, _faces


NAME = 'Street · mortar in the factory wall'
SOURCE = 'Pile -1 | mortar'
WALL = 'Enceinte • 61'
RIVER = 'Wall · bridge approach · '
SHARED = 'Map · Shared town surfaces'
BOND = .002


def _returns():
    objects = bpy.context.scene.objects
    for first in (0,10):
        rows = []
        for i in range(10):
            j = first+i
            keys = [WALL+(f'.{j:03d}' if j else '')]
            if first == 0:
                keys += [RIVER+f'{bay}.{i:02d}' for bay in range(1,5)]
            course = []
            for key in keys:
                item = objects[key]
                assert item.visible_get() and not item.parent and not item.modifiers, key
                p = _coords(item)
                assert p.shape == (8,3)
                course.append([p.min(0), p.max(0)])
            a = np.asarray(course)
            assert np.max(np.ptp(a[:,:,1:],axis=0)) < .00001
            assert not np.any(np.abs(a[:-1,1,0]-a[1:,0,0]) > .00001)
            rows.append([a[0,0], a[-1,1]])
        bounds = np.asarray(rows)
        assert np.max(np.ptp(bounds[:,:,0],axis=0)) < .00001
        left,right = bounds[:,0,0].min(),bounds[:,1,0].max()
        assert abs(right-left-(15.52 if first==0 else 2.92)) < .00001
        # Place the joint 12.5 mm inside the narrower brick face.
        back,front = bounds[:,0,1].max()+.0125,bounds[:,1,1].min()-.0125
        gaps = np.column_stack((bounds[:-1,1,2],bounds[1:,0,2]))
        widths = gaps[:,1]-gaps[:,0]
        assert .0009 < widths.min() and widths.max() < .039
        assert abs(widths.sum()-.140) < .00001
        yield left,right,back,front,gaps


def _beds():
    points, faces = [], []
    for left,right,back,front,gaps in _returns():
        for lower,upper in gaps:
            i = len(points)
            points.extend((x,y,z) for z in (lower-BOND,upper+BOND)
                          for x,y in ((left,back),(right,back),(right,front),(left,front)))
            faces.extend(((i+3,i+2,i+1,i),(i+4,i+5,i+6,i+7)))
            for j in range(4):
                a,b = i+j,i+(j+1)%4
                faces.append((a,b,b+4,a+4))
    return points,faces


def check():
    obj = bpy.context.scene.objects[NAME]
    assert obj.visible_get() and not obj.hide_render and obj.visible_camera
    assert obj.name in bpy.data.collections[SHARED].objects
    assert obj.data.materials[0] == bpy.data.objects[SOURCE].data.materials[0]
    points,faces = _beds()
    p = _coords(obj)
    f = _faces(obj)
    assert len(f)==216 and len(faces)==108 and np.max(np.abs(p-points)) < .000005
    a,b,c = p[f].transpose(1,0,2)
    centres = p.reshape(18,8,3).mean(1)
    assert np.all(np.ptp(f//8,axis=1)==0)
    assert np.all(np.sum(np.cross(b-a,c-a)*(a-centres[f[:,0]//8]),axis=1)>0)
    tree = BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True)
    count = 0
    for left,right,back,front,gaps in _returns():
        for a,b in gaps:
            for x in np.linspace(left+.001,right-.001,101):
                for z in np.linspace(a,b,5):
                    for sign,side in ((1,back),(-1,front)):
                        hit = tree.ray_cast((x,side-sign,z),(0,sign,0),1.1)[0]
                        assert hit is not None and abs(hit.y-side)<.00001
                        count += 1
    print('Factory wall: 18 mortar beds,', count, 'joint probes from street and garden')


def build():
    objects = bpy.context.scene.objects
    assert NAME not in bpy.data.objects
    mesh = bpy.data.meshes.new(NAME)
    points,faces = _beds()
    mesh.from_pydata(points,[],faces)
    mesh.materials.append(objects[SOURCE].data.materials[0])
    mesh.update()
    obj = bpy.data.objects.new(NAME,mesh)
    obj.color = objects[SOURCE].color
    for collection in objects[WALL].users_collection:
        collection.objects.link(obj)
    bpy.context.view_layer.update()
    check()
    return set()
