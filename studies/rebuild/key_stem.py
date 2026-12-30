"""Attach the gate key and the loose rivet heads below it in all three poses.

The key is visible near the lower edge of 186. The narrow stem, crosspin
and rivet shanks fit the existing parts. Their hidden lengths are estimates.
Keep the silhouette of both halves, the barrel taper and all three angles.
Run after gate_foot. No additional objects in the gate pose collections.
"""
import math

import bpy
import bmesh
import numpy as np
from mathutils import Vector

from crossing import BEFORE, BEYOND
from gate_foot import AXLES, OLD, POSES, RIMS, _copy, _tree
from turn import _coords


METAL = 'Rail et tringlerie • engrenage | brushed'
BASE = 622
SIDES = 12
BOW = (1588, 1602, 1664, 1678)
# The first head in each of three rows already cuts the case.
SEATED = {144, 423, 6430}
HEADS = (
    *((RIMS, i, i+112) for i in range(3754, 4650, 112)),
    *((RIMS, i, i+45) for start in (5446,6430) for i in range(start,start+180,45)),
    *((METAL, i, i+45) for start in (144,423) for i in range(start,start+135,45)),
)


def _rod(bm, inv, a, b, radius):
    axis = Vector(b-a).normalized()
    u = axis.cross(Vector((0,0,1))).normalized()
    v = axis.cross(u)
    rings = []
    for centre in (a,b):
        ring = []
        for i in range(SIDES):
            t = 2*math.pi*i/SIDES
            offset = (u*math.cos(t)+v*math.sin(t))*radius
            ring.append(bm.verts.new(inv @ (Vector(centre)+offset)))
        rings.append(ring)
    low,high = rings
    bm.faces.new(low[::-1])
    bm.faces.new(high)
    for i in range(SIDES):
        bm.faces.new([low[i-1],low[i],high[i],high[i-1]])
    assert all(e.is_manifold and e.is_contiguous for p in low+high for e in p.link_edges)


def _parts(obj):
    # Both bars meet inside the two original bent ends. The barrel axis
    # stays the same across the tapered and cylindrical sections.
    body = _coords(bpy.data.objects[AXLES[0]])
    base = body[180:200].mean(0)
    top = body[200:220].mean(0)
    assert np.linalg.norm(base[:2]-top[:2]) < .00001
    a,b = (body[i:i+7].mean(0) for i in (1595,1671))
    middle = (a+b)/2
    radial = middle-base
    radial[2] = 0.
    radial /= np.linalg.norm(radial)
    assert .147 < np.linalg.norm(a-b) < .149
    yield middle-.099*radial, middle, .010
    yield a,b,.010
    # Fit each shank radially from the current head into the actual face
    # of the twenty-sided casting, a little past the point of contact.
    shell = _tree(bpy.data.objects[AXLES[0]], (180,220))
    coords = {RIMS:_coords(bpy.data.objects[RIMS]), METAL:_coords(obj)}
    for key,first,end in HEADS:
        if first in SEATED:
            continue
        head = coords[key][first:end].mean(0)
        ray = base-head
        ray[2] = 0.
        ray /= np.linalg.norm(ray)
        distance = shell.ray_cast(head,ray,.08)[3]
        assert distance is not None and .009 < distance < .065, first
        yield head, head+(distance+.007)*ray, .005


def check():
    objects = bpy.data.objects
    for prefix,arm in zip(POSES,AXLES):
        metal = objects[prefix+METAL]
        body = objects[arm]
        assert metal.data == objects[METAL].data
        vertices = _coords(metal)
        old = _coords(objects[OLD+metal.name])
        assert old.shape == (BASE,3) and np.allclose(old,vertices[:BASE],rtol=0,atol=.000005)

        def rod(j):
            a = BASE+2*SIDES*j
            return _tree(metal,(a,a+2*SIDES))

        stem,crosspin = rod(0),rod(1)
        assert stem.overlap(_tree(body,(220,260))) and stem.overlap(crosspin), arm
        for i in BOW:
            assert crosspin.overlap(_tree(body,(i,i+14))), (arm,i)
        shell = _tree(body,(180,220))
        index = 2
        for key,first,end in HEADS:
            head = _tree(objects[prefix+key],(first,end))
            if first in SEATED:
                assert head.overlap(shell), (arm, first)
            else:
                pin = rod(index)
                assert pin.overlap(head) and pin.overlap(shell), (arm, first)
                index += 1
        assert len(vertices) == BASE+index*2*SIDES
        if prefix == POSES[-1]:
            # All added parts must lie farther from the through route
            # than the closest point on the unmodified key.
            dx,dy = np.subtract(BEYOND,BEFORE)
            normal = np.array([-dy,dx])/math.hypot(dx,dy)
            bow = np.concatenate([_coords(body)[i:i+14,:2] for i in BOW])
            clearance = np.min((vertices[BASE:,:2]-BEFORE) @ normal)
            assert clearance > np.min((bow-BEFORE) @ normal) > .32
    print('Gate key: three stems and crosspins engaged, 22 seated heads per pose')


def build(reserve):
    keys = [prefix+METAL for prefix in POSES]
    obj = _copy(keys,reserve)
    mesh = obj.data
    assert len(mesh.vertices)==BASE and len(mesh.materials)==1
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        inv = obj.matrix_basis.inverted()
        for a,b,r in _parts(obj):
            _rod(bm,inv,a,b,r)
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()
    bpy.context.view_layer.update()
    check()
    return set(keys)
