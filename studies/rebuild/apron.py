"""Pave the south footway from the gate apron to the canal landing.

Use the same edge as junction.py and the surviving joints on the gate side.
Run after bank, bridge, seat, kerb and junction. Dimensions are a working fit
in metres. Preserve the bench pad, lamp plinth and riverside coping.
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from bridge import _islands, _read, _write
from junction import WEST, EAST, limits
from kerb import _edit, _stone

FLAGS = 'Retour • Trottoirs | '
DECK = 'Pont • chaussée | pavéPont'
FRONT = 'Pont • mobilier des rives | bordPont'
COURSE = 'Pont • retour de pierre | rivePont'
BACK = -13.205
LIP = -11.119
BANK = 9.485
LIGHT = 9.166
JOINT = 1.224


def _blocks(obj, match, count):
    points = _read(obj)
    pieces = [ids for ids in _islands(obj.data) if len(ids) == 8 and match(*points[ids].mean(0))]
    if len(pieces) != count:
        raise ValueError(f'{obj.name}: expected {count} blocks, got {len(pieces)}')
    return [i for ids in pieces for i in ids]


def _start(objects):
    """Clip the last straight gutter setts and kerb at the new bend."""
    for material, count in [(1, 1), (3, 1), (7, 1), (8, 2)]:
        obj = objects[FLAGS + str(material)]
        points = _read(obj)
        fitted = points.copy()
        remove = []
        found = 0
        for ids in _islands(obj.data):
            x, y, z = points[ids].T
            if not (-13.21 < y.min() < -12.8 and x.max() > WEST):
                continue
            if len(ids) != 8 or x.max() > -6.89:
                raise ValueError('Unexpected straight kerb end')
            if x.min() > WEST:
                remove.extend(ids)
            else:
                fitted[ids, 0] = x.clip(max=WEST-.004)
            found += 1
        if found != count or not _write(obj, points, fitted, remove):
            raise ValueError('Unexpected gutter joints: ' + obj.name)
        yield obj.name


def _inner(x):
    t = max(0., min(1., (x-WEST)/(EAST-WEST)))
    return BACK + t*(LIP-BACK)


def _grade(y):
    return .012 + (.1125-.012) * (y-BACK)/(LIP-BACK)


def _ramp(solid, xy):
    """A tapered paving stone, with its joints inset on all sides."""
    cx = sum(a for a,b in xy)/len(xy)
    cy = sum(b for a,b in xy)/len(xy)
    def section(inset, dz):
        ring = []
        for a,b in xy:
            x, y = a+(cx-a)*inset, b+(cy-b)*inset
            ring.append((x,y,.001 if dz is None else _grade(y)+dz))
        return ring
    solid([section(.012, None), section(.012, -.004), section(.025, 0.)])


def _edge(solid, a, b):
    def cap(x):
        return _grade(_inner(x)) + .010 + .037*min(1., (x-WEST)/(EAST-WEST))
    def ring(d, z):
        p = a+d
        q = b-d
        return [(x, y, .001 if z is None else cap(x)+z) for x,y in (
            (p, _inner(p)+d), (q, _inner(q)+d),
            (q, limits(q)[0]-d), (p, limits(p)[0]-d))]
    solid([ring(.003, None), ring(.003, -.005), ring(.008, 0.)])


def _rim(objects):
    # Two short, partly superimposed kerbs were crossing the sidewalk.
    # Reuse their materials in one course, ending at the old lamp slab.
    first = objects[FRONT]
    remove = _blocks(first, lambda x,y,z: -12 < y < -10 and x < 10, 22)
    with _edit(first, remove) as solid:
        for start, stop, count in ((WEST,EAST,10), (EAST,JOINT,12)):
            step = (stop-start)/count
            for i in range(count):
                _edge(solid, start+i*step, start+(i+1)*step)
    yield first.name
    last = objects[COURSE]
    remove = _blocks(last, lambda x,y,z: -12 < y < -10 and x < 10, 29)
    with _edit(last, remove) as solid:
        for i in range(29):
            step = (LIGHT-JOINT)/29
            _edge(solid, JOINT+i*step, JOINT+(i+1)*step)
        # The pavement meets the coping at 9.485 m. Extend the bedding
        # 56 mm beneath the coping to close its open transverse joints.
        bed = []
        for x in (WEST-.001, EAST, BANK+.056):
            y = limits(x)[0]+.0005
            # Recess the mortar behind the individual vertical stone faces.
            # A shallow toe prevents daylight below them at road level.
            bed.append([(x, BACK, -.073), (x,y,-.073),
                        (x,y,.0035), (x,y-.012,.0035),
                        (x,y-.012,_grade(y-.012)-.011), (x,BACK,_grade(BACK)-.011)])
        solid(bed)
    yield last.name


def _fan(objects):
    obj = objects[DECK]
    remove = _blocks(obj, lambda x,y,z: -12 < y < -10 and -4 < x < 9.16, 20)
    with _edit(obj, remove) as solid:
        # Each row starts with a half stone at the oblique joint. All
        # three rows share the same crossfall with the straight footway.
        dx = (EAST-WEST)/6
        for j in range(3):
            start = WEST + 2*j*dx
            y0 = _inner(start)
            y1 = _inner(start+2*dx)
            for i in range(6-2*j):
                a, b = start+i*dx, start+(i+1)*dx
                row = [(a,y0), (b,y0), (b,min(y1,_inner(b)))]
                if i:
                    row.append((a,min(y1,_inner(a))))
                _ramp(solid, row)

        # Match the 20 original slabs leading up to the bridge light.
        for n,lo,hi in ((19,BACK,-12.548), (20,-12.548,-11.903), (20,-11.903,LIP)):
            step = (BANK-EAST)/n
            for i in range(n):
                a,b = EAST+i*step, EAST+(i+1)*step
                _ramp(solid, [(a,lo),(b,lo),(b,hi),(a,hi)])
        # Fill the corner between the last full flag, the untouched
        # square lamp slab, and the lower end of the coping.
        _stone(solid, [(LIGHT+.002,LIP), (BANK,LIP), (BANK,-11.021), (LIGHT+.002,-11.021)],
               -.05,.121,.004)
        _stone(solid, [(BANK+.002,-11.252), (9.957,-11.252),
                       (9.957,-11.021), (BANK+.002,-11.021)], -.052,.157,.006)
    yield obj.name


def _flags(objects):
    """Carry the staggered wall-side flags around the bench, leaving its pad."""
    rows = [
        (-6.732, BANK, -16.40, -15.978, 18, .004),
        (-6.732, BANK, -15.978, -15.055, 19, .006),
        (-6.732, 6.98, -15.055, -14.132, 15, .008),
        (-6.900, 6.98, -14.132, BACK, 16, .010),
        (6.98, BANK, -13.81, BACK, 3, .006)]
    for k in range(4):
        obj = objects[FLAGS + str(k)]
        with _edit(obj) as solid:
            if k == 0:
                # Short closing stone beside the end of the existing sill.
                _stone(solid, [(-6.9,-14.45),(-6.737,-14.45),
                               (-6.737,-14.137),(-6.9,-14.137)], -.054, .006, .004)
            for j,(left,right,lo,hi,count,z) in enumerate(rows):
                width = (right-left)/count
                for i in range(count):
                    if (j+3*i+i//5)%4 != k:
                        continue
                    a,b = left+i*width+.005, left+(i+1)*width-.005
                    _stone(solid, [(a,lo+.005),(b,lo+.005),(b,hi-.005),(a,hi-.005)],
                           -.054, z+.0006*((i*3+j)%5-2), .005)
        yield obj.name


def check():
    """Test the actual flag tops, including the exposed pad beneath the seat."""
    objects = bpy.context.scene.objects
    banks = [DECK, FRONT, COURSE]
    stop_at = lambda x: limits(x)[0]
    start_at = lambda x: BACK
    if bpy.context.scene.get('street_scale'):
        import street_scale as scale
        banks = [scale.LIVE,scale.WALK]
        stop_at = scale.south
        start_at = lambda x: min(BACK,stop_at(x)-1.38)
    names = banks + [ 'Trottoir.001'] + [FLAGS+str(k) for k in range(4)]
    vertices, faces = [], []
    for name in names:
        obj = objects[name]
        start = len(vertices)
        vertices.extend(obj.matrix_basis @ v.co for v in obj.data.vertices)
        faces.extend(tuple(start+i for i in f.vertices) for f in obj.data.polygons)
    bvh = BVHTree.FromPolygons(vertices, faces)

    def surface(x, y):
        p = bvh.ray_cast(Vector((x,y,.32)), Vector((0,0,-1)), .35)[0]
        if p is None:
            raise ValueError(f'Uncovered pavement at {x:.3f}, {y:.3f}')
        return p.z

    # Exclude the old roadway, soil, planting and furniture from all probes.
    heights = []
    for i in range(344):
        x = WEST + (i+.5)*.05
        stop = stop_at(x)-.003
        start = start_at(x)
        for j in range(32):
            y = start + (stop-start)*(j+.5)/32
            heights.append(surface(x,y))
    assert min(heights) >= .0005 and max(heights) < .162
    for i in range(41):
        for j in range(18):
            z = surface(7.23+i*.05, -14.82+j*.05)
            assert abs(z+.019) < .00001
    print('South footway:', len(heights), 'approach probes and 738 seat pad probes')


def build() -> set[str]:
    bpy.context.view_layer.update()
    objects = bpy.context.scene.objects
    changed = set(_start(objects)) | set(_rim(objects)) | set(_fan(objects)) | set(_flags(objects))
    bpy.context.view_layer.update()
    check()
    return changed
