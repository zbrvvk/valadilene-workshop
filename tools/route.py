"""Report mesh surfaces inside a proposed path. Run on a trusted copy in Blender.
This is a segment test in world coordinates, not a navigation mesh or game logic.
"""
from pathlib import Path
import json
import sys
import numpy as np
import bpy

ROOT = Path(__file__).resolve().parents[1]
trial = sys.argv[-2:] == ["--", "detour"]
route_file = "studies/forest/detour.json" if trial else "routes/forest.json"
route = json.loads((ROOT / route_file).read_text(encoding="utf-8"))
points = np.asarray(route["centreline_xy_m"], dtype=np.float64)
radius = route["width_m"] / 2
bottom, top = route["z_m"]
scene = bpy.context.scene
assert scene.name.startswith("01 ") and scene.unit_settings.scale_length == 1
visible = set()

def collect(layer):
    if layer.exclude or layer.collection.hide_render:
        return
    visible.update(x.name for x in layer.collection.objects)
    for child in layer.children:
        collect(child)

def intersects(vertices, faces, lo, hi):
    """Separating axes for a triangle and an axis-aligned box, including contact."""
    tri = vertices[faces]
    mask = (tri.max(1) >= lo).all(1) & (tri.min(1) <= hi).all(1)
    tri = tri[mask]
    if not len(tri):
        return False
    tri -= (hi + lo) / 2
    extent = (hi - lo) / 2
    edges = np.roll(tri, -1, axis=1) - tri
    axes = [np.cross(edges[:, 0], edges[:, 1])]
    axes.extend(np.cross(edges[:, j], axis) for j in range(3) for axis in np.eye(3))
    ok = np.ones(len(tri), dtype=bool)
    for axis in axes:
        projections = np.einsum("ij,ikj->ik", axis, tri)
        bound = np.einsum("ij,j->i", np.abs(axis), extent) + 1e-6
        ok &= (projections.min(1) <= bound) & (projections.max(1) >= -bound)
        if not ok.any():
            return False
    return bool(ok.any())

def segments(vertices, faces):
    vmin, vmax = vertices.min(0), vertices.max(0)
    if vmin[2] > top or vmax[2] < bottom:
        return
    for i, (a, b) in enumerate(zip(points, points[1:]), 1):
        if (np.minimum(a,b) - radius > vmax[:2]).any() or (np.maximum(a,b) + radius < vmin[:2]).any():
            continue
        length = np.linalg.norm(b-a)
        x, y = (b-a) / length
        local = (vertices - [*a, 0]) @ np.array([[x,-y,0], [y,x,0], [0,0,1]])
        if intersects(local, faces, np.array([0,-radius,bottom]), np.array([length,radius,top])):
            yield i

collect(scene.view_layers[0].layer_collection)
count = 0
for obj in scene.objects:
    if obj.type != 'MESH' or obj.name not in visible or obj.hide_render or not obj.visible_camera:
        continue
    if obj.name.startswith(('LXXXI · Brume', 'LXXX · Vapeur','LXXX · Brume','LXXIX · Brume','LXXXII · Взвесь','LXXXII · Свет в мастерской')):
        continue
    mesh = obj.data
    if not len(mesh.vertices):
        continue
    co = np.empty(3 * len(mesh.vertices), dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    world = np.asarray(obj.matrix_world)
    xyz = co.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3]
    if np.any(xyz.min(0)[:2] > points.max(0) + radius) or np.any(xyz.max(0)[:2] < points.min(0) - radius):
        continue
    mesh.calc_loop_triangles()
    tri = np.empty(len(mesh.loop_triangles)*3, dtype=np.int32)
    mesh.loop_triangles.foreach_get("vertices", tri)
    for i in segments(xyz, tri.reshape(-1,3)):
        print(f"Segment {i}: {obj.name}")
        count += 1
print(f"{len(points)-1} segments, {np.linalg.norm(np.diff(points,axis=0), axis=1).sum():.2f} m. Segment/object hits: {count}")
