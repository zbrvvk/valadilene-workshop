"""Keep a continuous walking surface from the hotel across the open bridge.

Run before bend so the rock normals and the nearby roots are fitted to
the revised cut. The original arch, coping, lamps and handrails stay put.
The extent of rock trimming and the clear strip are modelling decisions.
"""
import math

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

from bridge import _islands
from slope import _coords, _faces, _write


STONE = 'Pont • frontière de la forêt | '
FLAGS = 'Pont • chaussée | pavéPont'
ARCH = 'Pont • voûte | voiePont'
BASE = 'Pont • canal | schistePont'
STEMS = 'Pont • voûte | ifPont'
MASONRY = ('Pont • voûte | bordPont', 'Pont • voûte | schistePont',
           'Pont • voûte | rivePont', 'Pont • rive nord | rivePont',
           'Relief • pont et berges | pierre de taille')
Y = -8.19


def _save(obj, reserve):
    saved = obj.copy()
    saved.name = 'Earlier crossing · '+obj.name
    reserve.objects.link(saved)


def _cut(obj, reserve):
    # Both the stone and the moss contain separate faces of the same
    # outcrop. Apply one continuous map, retaining the high seat of the
    # existing roots. The north road edge is y = -5.402.
    p = _coords(obj)
    x, y, _ = p.T
    mask = (x>27.) & (x<34.5) & (y>-8.) & (y<-5.25)
    assert -7.02 < y[mask].min() < -6.98
    new = p.copy()
    new[mask,1] = -5.25 + .24*(y[mask]+5.25)
    # The boundary is a cut through the face field, not through an
    # unrelated outcrop. Test all active triangles before saving.
    triangles = _faces(obj)
    ids = triangles[mask[triangles].any(1)]
    assert np.all(p[ids,1] > -8) and np.ptp(p[ids,0]) < 7.
    a,b,c = new[ids].transpose(1,0,2)
    assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min() > 1.e-8
    _save(obj,reserve)
    _write(obj,p,new)


def _flags(obj, p):
    """Identify the two original rows of eight-vertex rectangular slabs."""
    for part in _islands(obj.data):
        if len(part) != 8:
            continue
        box = p[part]
        x,y,z = box.mean(0)
        if not (23.38<x<37.2 or (-4<x<-1.5 and y>Y)):
            continue
        if not (-11.9<y<-4.48 and abs(box[:,2].max()-.1125)<.0001):
            continue
        assert .62 < np.ptp(box[:,0]) < .64
        yield np.asarray(part)


def _shoulders(obj,reserve):
    # Seat the exposed undersides on soil or on the existing stone bed.
    # Preserve the tread level and the irregular joints between courses.
    p = _coords(obj)
    new = p.copy()
    blocks = list(_flags(obj,p))
    assert len(blocks)==46
    aligned = 0
    for part in blocks:
        x, y, z = p[part].T
        assert abs(z.min()+.0005) < .0001
        new[part[z<0],2] = -.054 if 23 < x.min() < 31.39 else -.027
        if x.min()>28:
            # Close the 36–146 mm strip of exposed grass alongside the
            # approach. The road has its own edge under the first courses.
            if y.mean() < Y:
                new[part[y>y.mean()],1] = -10.978
            else:
                new[part[y<y.mean()],1] = -5.402
            aligned += 1
    assert aligned == 28
    _save(obj,reserve)
    _write(obj,p,new)


def _hanging_plants(objects, reserve):
    """Seat 19 bunches under the north coping. Preserve their front elevation."""
    from approach import _sample_meshes
    backing = _sample_meshes(objects[n] for n in MASONRY)
    obj = objects[STEMS]
    p = _coords(obj)
    new = p.copy()
    upper, lower = new.reshape(76,2,7,3).transpose(1,0,2,3)
    assert np.all(upper[:,:,2].min(1) > lower[:,:,2].max(1)+.38)
    if reserve is not None:
        # The original upper rings projected in front of the masonry.
        # Reach the actual face of the nearest stone at each root.
        for i in range(0,76,4):
            # Pull the free ends back as a group to keep their original
            # spacing and vertical fall, allowing for projections below.
            shift = .3
            for j in range(i,i+4):
                centre = upper[j].mean(0)
                distance = backing.ray_cast(centre,(0,-1,0),.32)[3]
                assert distance is not None and .045 < distance < .28
                upper[j,:,1] -= distance+.012
                clearance = backing.ray_cast(lower[j].mean(0),(0,-1,0),.32)[3]
                shift = min(shift,distance-.014)
                if clearance is not None:
                    shift = min(shift,clearance-.022)
            lower[i:i+4,:,1] -= max(0.,shift)
        _save(obj,reserve)
        _write(obj,p,new)
    else:
        delta = lower.mean(1)-upper.mean(1)
        assert np.max(abs(delta[:,1]/delta[:,2])) < .25
        faces = _faces(obj)
        assert not np.ptp(faces//14,axis=1).any()
        stems = BVHTree.FromPolygons(p,faces,all_triangles=True)
        touching = {int(faces[i,0]//14) for i,j in stems.overlap(backing)}
        assert touching == set(range(76)), set(range(76))-touching
        print('North spandrel:',len(touching),'hanging stems in contact with stone')


def build(reserve):
    objects = bpy.context.scene.objects
    changed = {FLAGS, STEMS}
    _hanging_plants(objects,reserve)
    _shoulders(objects[FLAGS],reserve)
    for key in ('roc','mousse'):
        _cut(objects[STONE+key],reserve)
        changed.add(STONE+key)
    bpy.context.view_layer.update()
    return changed


def _supports(objects):
    from approach import _sample_meshes
    key,expected = FLAGS,46
    if bpy.context.scene.get('street_scale'):
        # Four west slabs gave way to the wider road. The east end
        # still needs its original support and alignment tests.
        from street_scale import LIVE
        key,expected = LIVE,42
    obj = objects[key]
    p = _coords(obj)
    foundation = _sample_meshes([objects[BASE],objects['Sol.004']])
    count = aligned = 0
    for part in _flags(obj,p):
        x,y,z = p[part].T
        if x.min()>28:
            assert abs(np.min(abs(y-Y))-2.788)<.0001
            aligned += 1
        for u in np.linspace(x.min(),x.max(),5):
            for v in np.linspace(y.min(),y.max(),5):
                hit = foundation.ray_cast((u,v,.2),(0,0,-1),.4)[0]
                assert hit and .002 < hit.z-z.min() < .031, (u,v,z.min(),hit)
                count += 1
    assert count==expected*25 and aligned==28
    print('Bridge approaches:',count,'support samples under',expected,'flags')


def _sweep(tree, names, floor):
    """Test the full strip between adjacent traces at three body levels."""
    steps,lanes,_ = floor.shape
    j = np.arange(steps*lanes).reshape(steps,lanes)[:-1,:-1].ravel()
    faces = np.vstack((np.column_stack((j,j+lanes,j+1)),
                       np.column_stack((j+lanes,j+lanes+1,j+1))))
    for h in (.11,.90,1.82):
        coords = floor.reshape(-1,3) + [0.,0.,h]
        layer = BVHTree.FromPolygons(coords,faces,all_triangles=True)
        contacts = layer.overlap(tree)
        if contacts:
            i,j = contacts[0]
            raise AssertionError(('Crossing obstructed',names[j],h,coords[faces[i,0]]))


def _lane(tree, names, profile, a, b, half, lanes):
    # The horizontal distance between successive sections is at most 25 mm.
    d = np.array(b)-a
    normal = np.array([-d[1],d[0]])/np.linalg.norm(d)
    path = np.linspace(a,b,1+math.ceil(np.linalg.norm(d)/.025))
    xy = path[:,None,:]+normal*np.linspace(-half,half,lanes)[None,:,None]
    points = np.empty((*xy.shape[:2],3))
    points[:,:,:2] = xy
    points[:,:,2] = np.interp(xy[:,:,0],*profile)
    for p in points.reshape(-1,3):
        x,y,z = p
        hit,_,i,_ = tree.ray_cast((x,y,z+.34),(0,0,-1),.48)
        assert hit and abs(hit.z-z)<.115, (x,y,z,hit,names[i] if i is not None else None)
        p[2] = hit.z
        top,_,j,_ = tree.ray_cast((x,y,hit.z+.07),(0,0,1),1.81)
        assert top is None, (x,y,hit.z,top,names[j])
    step = np.max(np.abs(np.diff(points[:,:,2],axis=0)))
    assert step < .11, step
    _sweep(tree,names,points)
    return points.shape[0]*lanes,step


def check():
    from sacristy import _region
    objects = bpy.context.scene.objects
    _supports(objects)
    _hanging_plants(objects,None)
    # Use the actual arch sections as the reference grade. Test against
    # evaluated scene geometry, including railings, planting and furniture.
    p = _coords(objects[ARCH]).reshape(78,4,3)
    edge = np.vstack((p[:,0,:],p[-1,1,:]))
    peak = .895 if bpy.context.scene.get('street_layout','').startswith('CIII ·') else 1.375
    assert np.all(np.diff(edge[:,0])>0) and abs(edge[:,2].max()-peak)<.01
    profile = edge[:,0],edge[:,2]
    tree,names = _region(objects,(-6.4,-10.17,-.19),(46.55,-2.56,3.4),lambda _:False)
    a = _lane(tree,names,profile,(-6.,-2.66),(-6.,Y),.31,7)
    b = _lane(tree,names,profile,(-6.,Y),(46.45,Y),1.93,25)
    print('Hotel to east bend:',a[0]+b[0],'floor and headroom samples,',
          '3 swept levels, peak changes (m)',round(a[1],4),round(b[1],4))
