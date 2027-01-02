"""Expose the road already laid below the former transverse path ends.

The closed gate foreground in 061 ends before these slabs. Street views
show the road continuing past the approaches. In the assembled map the
old path ends cross the carriageway and stop partway through the setts.
Keep their original objects in the reserve and leave study 101 intact.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from junction import limits, SETTS
from turn import _coords, _faces


GATE = ('Allée.001', 'Bordure.002', 'Bordure.003')
HOTEL = ('Allée', 'Bordure', 'Bordure.001')
GATE_FLOOR = ('Pavage • Grès.018', 'Pavage • Grès.019', 'Chemin', 'Seuil | road')
HOTEL_FLOOR = (SETTS, 'Pont • canal | schistePont', 'Pont • canal | voiePont',
               'Pont • terre humide | bordPont', 'Pont • terre humide | pavéPont',
               'Hôtel • pavage | htPave', 'Hôtel • pavage | htEdge',
               *('Retour • Trottoirs | '+str(i) for i in range(4)))


def _surface(keys, x0, x1, y0, y1):
    # Check physical stone and bedding separately from leaves and grasses.
    vertices, triangles, owners = [], [], []
    for j,key in enumerate(keys):
        obj = bpy.context.scene.objects[key]
        assert obj.visible_get() and not obj.hide_render and obj.visible_camera, key
        assert not obj.parent and not obj.modifiers, key
        f = _faces(obj)
        triangles.extend((f+len(vertices)).tolist())
        vertices.extend(_coords(obj).tolist())
        owners.extend([j]*len(f))
    tree = BVHTree.FromPolygons(vertices, triangles, all_triangles=True)
    x = np.linspace(x0, x1, 1+int(np.ceil((x1-x0)/.025)))
    y = np.linspace(y0, y1, 1+int(np.ceil((y1-y0)/.025)))
    z = np.empty((len(y), len(x)))
    hit = np.empty_like(z, dtype=int)
    for i,b in enumerate(y):
        for j,a in enumerate(x):
            p,_,idx,_ = tree.ray_cast((a,b,.26), (0,0,-1), .35)
            if p is None:
                raise ValueError(('Missing street surface', a,b))
            z[i,j], hit[i,j] = p.z, owners[idx]
    return x,y,z,hit


def check():
    for key in GATE + HOTEL:
        obj = bpy.data.objects[key]
        group, = obj.users_collection
        assert group.hide_render and group.hide_viewport and not obj.visible_get(), key
        assert bpy.data.objects['Study 101 · '+key].data == obj.data, key
    _,_,z,who = _surface(GATE_FLOOR, -15.13,-12.87,-12.80,-9.38)
    count = z.size
    assert -.047 < z.min() and z.max() < -.031
    assert np.mean(who<2) > .60 and np.any(who==1)
    assert all(np.max(np.abs(np.diff(z,axis=i)))<.016 for i in (0,1))

    x,y,z,who = _surface(HOTEL_FLOOR, -7.25,-4.75,-6.26,-.24)
    # Separate the sloping kerb and the level forecourt from the traffic lane.
    def hotel_edge(a):
        return limits(a)[1]
    if bpy.context.scene.get('hotel_bend'):
        from hotel_bend import north as hotel_edge
    inset = np.array([hotel_edge(a) for a in x])[None,:]-y[:,None]
    lane = inset>0
    if bpy.context.scene.get('hotel_bend'):
        # Each straight curb stone is a chord of the smooth boundary.
        # Check the overlap separately at the actual face, including the
        # two points within 0.4 mm of the mathematical edge.
        rim = lane & (who==HOTEL_FLOOR.index('Pont • terre humide | bordPont'))
        assert inset[rim].max(initial=0)<.0006
        assert (z[rim]<.113).all()
        lane &= ~rim
    walk = np.broadcast_to(y[:,None] >= -3.75, z.shape)
    assert -.025 < z.min() and z.max() < .113
    assert z[lane].max() < .012 and np.mean(who[lane]==0) > .80
    assert -.003 < z[walk].min() and z[walk].max() < .031
    print('Gate and hotel: six old path parts in reserve,', count+z.size,
          'surface probes over both footprints')


def build(reserve):
    # Never edit shared mesh data. Only the town objects lose their links
    # to the live street and to the overview collection.
    keys = GATE + HOTEL
    for key in keys:
        obj = bpy.context.scene.objects[key]
        assert obj.visible_get() and not obj.parent and not obj.modifiers, key
        before = tuple(obj.users_collection)
        reserve.objects.link(obj)
        for group in before:
            group.objects.unlink(obj)
    bpy.context.view_layer.update()
    check()
    return set(keys)
