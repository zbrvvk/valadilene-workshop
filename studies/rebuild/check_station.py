"""Sample both station walks and the open doorway in the saved town.

Run with Blender in scene 01 after station.build and entrance.build.
Lengths are in world metres. These are finite mesh probes, not a character
controller or a claim about the exact path or scale in the original scenes.
"""
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


# Enter the west side of the fountain from the factory gate. Pass between
# the two southwest lamps for the direct path or continue through the park.
START = [(-14, -38.10), (-15.65, -38.75), (-16.25, -40.4)]
JOIN = (-39.91, -72.09)
DIRECT = START[-1:] + [
    (-16, -41.35), (-15.4, -42.75), (-15.7158, -43.63), (-19.56, -48.89),
    (-29.10, -63.45), JOIN]
PARK = START[-1:] + [
    (-23, -40.4), (-35.2, -40.4), (-35.2, -43.7), (-36.6, -46.9),
    (-37.14, -47.17), (-44.7, -48.91), (-49.3, -60.97), (-48.8445, -62.99), JOIN]
FOOT = [JOIN, (-38.61, -73.60), (-38.61, -73.86)]
STEPS = [FOOT[-1], (-38.61, -76.44)]
TERRACE = [STEPS[-1], (-38.61, -78), (-36.445, -80.40), (-36.445, -82.08)]
ENTRY = [TERRACE[-1], (-36.445, -82.11), (-36.445, -82.38),
         (-36.445, -82.42), (-36.445, -83.60)]
WALKS = [('Fountain', START), ('Direct', DIRECT), ('Western turn', PARK),
         ('Stair approach', FOOT), ('Stairs', STEPS), ('Terrace', TERRACE),
         ('Sill and platform', ENTRY)]
OFFSETS = np.linspace(-.32, .32, 9)


def _grade(y):
    # Approximate the slope for longitudinal clearance rays. Actual floor
    # and nosing positions are measured separately from the meshes below.
    return np.interp(-y, [73.89, 76.02, 76.415, 82.08, 82.11, 82.38, 82.42],
                     [.021, 1.222, 1.212, 1.837, 2.007, 2.007, 2.157])


def _probes():
    strips = []
    lines = []
    for label, path in WALKS:
        sections = []
        for a, b in zip(path, path[1:]):
            dx, dy = np.subtract(b, a)
            length = np.hypot(dx, dy)
            gap = .02 if path is STEPS or path is ENTRY else .05
            axis = np.linspace(a, b, 1 + int(np.ceil(length/gap)))
            normal = np.array([-dy, dx])/length
            xy = axis[:, None] + OFFSETS[None, :, None]*normal
            sections.append(xy)
            # Longitudinal rays also catch walls and vertical panes missed
            # by a row of downward probes.
            ends = xy[[0, -1]]
            grade = _grade(ends[:, :, 1])
            for rise in (.25, .90, 1.40, 1.75):
                lines.extend(np.dstack((ends, grade+rise)).transpose(1, 0, 2))
        strips.append(np.concatenate(sections))
    for x in np.linspace(-37.045, -35.845, 61):
        for z in np.linspace(2.17, 3.95, 90):
            lines.append(((x, -81.50, z), (x, -84., z)))
    return strips, np.asarray(lines)


def trace(coords, lines, upper, low, high, ignore=()):
    """Trace the evaluated mesh surfaces of the active, visible scene."""
    z = np.full(len(coords), -10.)
    names = np.full(len(coords), None, dtype=object)
    left, right = lines.min(1), lines.max(1)
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in bpy.context.scene.objects:
        if (obj.name in ignore or obj.type != 'MESH' or obj.hide_render or not obj.visible_get()
                or not obj.visible_camera or obj.display_type in ('BOUNDS', 'WIRE')
                or 'Brume' in obj.name or 'Vapeur' in obj.name):
            continue
        item = obj.evaluated_get(deps)
        mat = item.matrix_world
        bounds = np.array([mat @ Vector(p) for p in item.bound_box])
        a, b = bounds.min(0), bounds.max(0)
        if (a > high).any() or (b < low).any():
            continue
        vertical = np.flatnonzero(((coords >= a[:2]) & (coords <= b[:2])).all(1)
                                  & (z < b[2]) & (upper > a[2]))
        forward = np.flatnonzero(((right >= a) & (left <= b)).all(1))
        if not len(vertical) and not len(forward):
            continue
        # Work in world space at the mitres. Transforming the very same
        # contact point into two local spaces can miss both by a few µm.
        if len(item.data.vertices) <= 512 and not obj.modifiers:
            tree = BVHTree.FromPolygons([mat @ v.co for v in item.data.vertices],
                                         [list(f.vertices) for f in item.data.polygons])
            mat = Matrix.Identity(4)
        else:
            tree = BVHTree.FromObject(obj, deps)
        inv = mat.inverted_safe()
        down = inv.to_3x3() @ Vector((0, 0, -1))
        for i in vertical:
            x, y = coords[i]
            hit = tree.ray_cast(inv @ Vector((x, y, upper[i])), down)[0]
            if hit is not None:
                height = (mat @ hit).z
                if height > z[i]:
                    z[i], names[i] = height, obj.name
        for i in forward:
            start, end = (inv @ Vector(v) for v in lines[i])
            step = end - start
            hit = tree.ray_cast(start, step.normalized(), step.length)[0]
            if hit is not None:
                raise ValueError(('Blocked path', obj.name, tuple(mat @ hit)))
        del tree
    return z, names


def _report(strips, z, names):
    offset = 0
    for (label, path), strip in zip(WALKS, strips):
        n = strip.shape[0]*len(OFFSETS)
        h = z[offset:offset+n].reshape(strip.shape[:2])
        who = names[offset:offset+n].reshape(strip.shape[:2])
        offset += n
        jumps = np.diff(h, axis=0)
        change = np.abs(jumps).max()
        print(label, n, 'vertical probes, min / max / largest change (m)',
              np.round([h.min(), h.max(), change], 4))
        peak = np.unravel_index(h.argmax(), h.shape)
        if path is STEPS or path is ENTRY:
            count = 8 if path is STEPS else 2
            assert np.all((jumps > .125).sum(0) == count), (label, (jumps > .125).sum(0))
            assert change < .18 and jumps.min() > -.025, label
            k = len(OFFSETS)//2
            rows = np.flatnonzero(jumps[:, k] > .125)+1
            print('First samples above rises (X, Y, Z)',
                  np.round(np.column_stack((strip[rows, k], h[rows, k])), 4).tolist())
            targets = .165 + .151*np.arange(8) if path is STEPS else [2.007, 2.155]
            assert np.allclose(h[rows], np.asarray(targets)[:, None], atol=.003)
            if path is STEPS:
                assert np.allclose(strip[rows, k, 1], -73.89-.29*np.arange(8), atol=.021)
            else:
                assert np.allclose(strip[rows, k, 1], [-82.092, -82.40], atol=.021)
        elif path is TERRACE:
            assert 1.20 < h.min() <= h.max() < 1.87 and change < .05, label
        else:
            assert -.10 < h.min() <= h.max() < .12 and change < .12, (label, strip[peak], who[peak])
    assert offset == len(z)


def check():
    bpy.context.view_layer.update()
    strips, lines = _probes()
    coords = np.concatenate(strips).reshape(-1, 2)
    upper = np.minimum(3.94, _grade(coords[:, 1])+2.1)
    z, names = trace(coords, lines, upper, (-50, -84, -.15), (-13, -37, 3.95))
    _report(strips, z, names)
    print('Station', len(coords), 'downward and', len(lines), 'clearance probes.',
          'Walk bands 0.64 m. Portal sampled over 1.20 m from Z 2.17 to 3.95.')


if __name__ == '__main__':
    check()
