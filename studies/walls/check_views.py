"""Read-only camera probes in the complete town scene. Blender 4.3.2."""
import sys

import bpy
from mathutils import Vector


# A and B are 33.44 mm apart on the same station joint.
A = (11.90328, 59.67, 1.66)
B = (11.93672, 59.67, 1.66)
C = (58.0, -0.09, 2.201)

PROBES = [
    ("072", "A", A, "Joints • Parvis | 01–12"),
    ("180", "A", A, "Joints • Parvis | 01–12"),
    ("180", "B", B, "Joints • Parvis | 01–12"),
    ("076", "C", C, "Joints • Canal est | 035–039"),
]


def first_hit(scene, depsgraph, prefix, xyz):
    camera, = (obj for obj in scene.objects
               if obj.type == "CAMERA" and obj.name.startswith(prefix + " "))
    optics = camera.data
    if optics.type != "PERSP":
        raise RuntimeError("The study expects a perspective camera")
    pose = camera.matrix_world.normalized()
    local = pose.inverted() @ Vector(xyz)
    depth = -local.z
    if not optics.clip_start < depth < optics.clip_end:
        raise RuntimeError(f"Outside the clipping range in {prefix}")
    # Project onto the uncropped 4 by 3 frame, including both camera shifts.
    r = scene.render
    ratio = (r.resolution_x * r.pixel_aspect_x) / (r.resolution_y * r.pixel_aspect_y)
    if abs(ratio - 4/3) > 0.0001:
        raise RuntimeError("Use the original 4:3 aspect ratio")
    frame = [v / -v.z for v in optics.view_frame(scene=scene)]
    for i in (0, 1):
        edges = [corner[i] for corner in frame]
        if not min(edges) <= local[i]/depth <= max(edges):
            raise RuntimeError(f"Outside the frame in {prefix}")
    delta = Vector(xyz) - pose.translation
    start = pose.translation + delta*(optics.clip_start/depth)
    length = delta.length * (optics.clip_end-optics.clip_start) / depth
    hit, pt, _, _, obj, _ = scene.ray_cast(depsgraph, start, delta.normalized(), distance=length)
    return (obj.name, tuple(round(i, 5) for i in pt)) if hit else (None, None)


town = bpy.context.scene
if not town.name.startswith("01 "):
    raise RuntimeError("Select the main town scene 01")
graph = bpy.context.evaluated_depsgraph_get()
matched = 0
for number, label, target, expected in PROBES:
    name, point = first_hit(town, graph, number, target)
    print(number, label, name, point, flush=True)
    matched += int(name == expected)
print("First hits on the expected backing:", matched, "of", len(PROBES))
if "--" in sys.argv and "--require-contact" in sys.argv[sys.argv.index("--")+1:] and matched != len(PROBES):
    raise RuntimeError("One or more rays missed the named backing")
