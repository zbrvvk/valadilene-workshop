"""Place the fountain lamps on the returns, keeping all five paths clear."""
import bpy
import numpy as np
from bridge import _read, _write

# Lamp ordering in the marble feet. Lamp 3 stood on the factory walk.
BEFORE = np.array([
    (-13.0345, -37.2738), (-14.8215, -37.2738),
    (-10.9099, -38.8226), (-10.1668, -40.5145),
    (-11.4440, -43.2080), (-12.8552, -44.1872),
    (-14.9720, -44.1224), (-16.4596, -43.1374),
    (-17.3480, -41.3504), (-16.7072, -38.6720),
])
AFTER = BEFORE.copy()
AFTER[[2, 3, 8, 9]] = [
    (-10.69, -39.58), (-10.69, -41.22), (-17.31, -41.22), (-17.31, -39.58)
]
FEET = 'Cour • Réverbères | marbre'
SCROLLS = 'LXXXIII · Volutes des candélabres'


def _labels(obj, points, expected):
    dist = np.linalg.norm(points[:, None, :2] - expected[None], axis=2)
    group = dist.argmin(axis=1)
    assert dist.min(axis=1).max() < .52, obj.name
    if obj.name == SCROLLS:
        assert set(group) == {3, 4}
    else:
        assert set(group) == set(range(10)), obj.name
    edges = np.empty((len(obj.data.edges), 2), dtype=np.int32)
    obj.data.edges.foreach_get('vertices', edges.ravel())
    assert np.all(group[edges[:, 0]] == group[edges[:, 1]]), obj.name
    return group


def _parts():
    return [obj for obj in bpy.context.scene.objects if obj.visible_get() and not obj.hide_render
            and obj.name.startswith(('Cour • Réverbères | ', 'Candélabres • ', SCROLLS))]


def check():
    parts = _parts()
    assert len(parts) == 14
    minimum = 10
    for obj in parts:
        points = _read(obj)
        ids = _labels(obj, points, AFTER)
        # Check the nearest edge of each pedestal to the walkway centreline.
        if obj.name == FEET:
            for i in (2, 3, 8, 9):
                vertices = points[ids == i]
                assert np.allclose(vertices[:, :2].mean(axis=0), AFTER[i], atol=.0002, rtol=0)
                minimum = min(minimum, abs(vertices[:, 1] + 40.4).min())
    assert .61 < minimum < .63
    print('Fountain lamps on side paths, clear width between feet (m)', round(minimum * 2, 4))


def build():
    bpy.context.view_layer.update()
    edited = set()
    for obj in _parts():
        pts = _read(obj)
        group = _labels(obj, pts, BEFORE)
        moved = pts.copy()
        moved[:, :2] += (AFTER - BEFORE)[group]
        if _write(obj, pts, moved, []):
            edited.add(obj.name)
    bpy.context.view_layer.update()
    check()
    return edited
