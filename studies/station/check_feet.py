"""Measure station sockets against the local stonework in Blender 4.3.2.

Read-only. Run on scene 01 with auto-execution disabled. The optional
--require-contact flag fails on unsupported feet or an unexpected count.
"""
import sys

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def components(obj):
    """Yield world-space points for each edge-connected piece."""
    mesh = bmesh.new()
    try:
        mesh.from_mesh(obj.data)
        mesh.transform(obj.matrix_world)
        visited = set()
        for start in mesh.verts:
            if start in visited:
                continue
            pending = [start]
            visited.add(start)
            for vertex in pending:
                for edge in vertex.link_edges:
                    other = edge.other_vert(vertex)
                    if other not in visited:
                        pending.append(other)
                        visited.add(other)
            yield [v.co.copy() for v in pending]
    finally:
        mesh.free()


def stone_tree(obj):
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    faces = [tuple(face.vertices) for face in obj.data.polygons]
    return BVHTree.FromPolygons(verts, faces)


def sockets(obj, terrace):
    for pts in components(obj):
        if len(pts) != (16 if terrace else 28):
            continue
        low = Vector(tuple(min(axis) for axis in zip(*pts)))
        high = Vector(tuple(max(axis) for axis in zip(*pts)))
        x, y, _ = (low + high) / 2
        width, depth, height = high - low
        if terrace:
            if not (18 < x < 35 and 59 < y < 62 and 1.19 < low.z < 1.46):
                continue
            if not (0.11 < width < 0.14 and 0.11 < depth < 0.14 and 0.14 < height < 0.21):
                continue
        elif not (0.07 < height < 0.09 and 0.08 < width < 0.13):
            continue
        # Centre of the lower ring. Its height varies on the sloping terrace.
        bottom = sorted(p.z for p in pts)[:len(pts) // 2]
        yield x, y, sum(bottom) / len(bottom)


def measure(objects, terrace):
    zone = 'terrasse' if terrace else 'perron'
    prefix = 'Parvis • ' + zone + ' | '
    metal = objects[prefix + ('ironS' if terrace else 'rimS')]
    stone = [stone_tree(objects[prefix + key]) for key in ('kerbS', 'roadS')]
    samples = sorted(sockets(metal, terrace))
    missed = 0
    for x, y, z in samples:
        hits = [tree.ray_cast((x, y, z + 0.08), (0, 0, -1), 0.30)[0] for tree in stone]
        levels = [hit.z for hit in hits if hit is not None]
        gap = z - max(levels) if levels else float('inf')
        missed += gap > 0.0001
        reading = f'{gap * 1000:+.2f} mm' if levels else 'no stone in range'
        print(f'{zone}  x={x:.4f} y={y:.4f}  {reading}')
    print(f'{zone}: {len(samples)} sockets, {missed} unsupported centres')
    return len(samples) == (18 if terrace else 8) and missed == 0


if __name__ == '__main__':
    objects = bpy.context.scene.objects
    results = [measure(objects, side) for side in (True, False)]
    if '--require-contact' in sys.argv and not all(results):
        raise RuntimeError('Check socket count and support at the station')
