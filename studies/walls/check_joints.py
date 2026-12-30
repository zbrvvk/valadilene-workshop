"""Read-only Blender check for the station and canal wall studies.

Run with --disable-autoexec. No saving, imports from the blend or scene edits.
The measurements are local to the selected masonry, in world coordinates.
"""
import sys

import bpy
from mathutils.bvhtree import BVHTree


SCENE = next(scene for scene in bpy.data.scenes if scene.name.startswith("01 "))
FRONT = "Parvis • terrasse | wallS"
FRONT_JOINTS = "Joints • Parvis | 01–12"
CANAL_JOINTS = "Joints • Canal est | 035–039"


def mesh(name):
    obj = SCENE.objects.get(name)
    if obj is None or obj.type != "MESH":
        raise RuntimeError(f"No matching wall mesh in this build: {name}")
    if obj.modifiers:
        raise RuntimeError(f"Check the evaluated surface first: {name}")
    verts = [obj.matrix_world @ v.co for v in obj.data.vertices]
    faces = [list(f.vertices) for f in obj.data.polygons]
    return verts, faces


def boxes(name, count):
    verts, faces = mesh(name)
    if len(verts) != 8 * count:
        raise RuntimeError(f"Unexpected block count in {name}")
    blocks = []
    for i in range(0, len(verts), 8):
        pts = verts[i:i+8]
        polys = [f for f in faces if i <= min(f) and max(f) < i+8]
        if {v for f in polys for v in f} != set(range(i, i+8)):
            raise RuntimeError(f"Unexpected indexing in {name} at {i}")
        bounds = [(min(axis), max(axis)) for axis in zip(*pts)]
        blocks.append((bounds, BVHTree.FromPolygons(verts, polys)))
    return blocks


def measure(label, blocks, axis, insert, samples):
    backing = boxes(insert, len(blocks)-1) if insert in SCENE.objects else None
    blocked = total = touching = 0
    for i, ((left, a), (right, b)) in enumerate(zip(blocks, blocks[1:])):
        start, stop = left[axis][1], right[axis][0]
        if start >= stop:
            raise RuntimeError(f"Recheck the order of the {label} blocks")
        fill = backing[i][1] if backing else None
        contact = bool(fill and fill.overlap(a) and fill.overlap(b))
        touching += int(contact)
        for x, z in samples(start, stop):
            for side, sign in ((0, 1), (1, -1)):
                y = left[1][side] - sign * 0.06
                ray = ((x, y, z), (0, sign, 0), left[1][1] - left[1][0] + 0.12)
                if any(block.ray_cast(*ray)[0] is not None for _, block in blocks):
                    raise RuntimeError(f"Probe intersects masonry at {x}, {z}")
                blocked += int(fill is not None and fill.ray_cast(*ray)[0] is not None)
                total += 1
        print(f"{label} {i+1:02d}   {(stop-start)*1000:.2f} mm   both sides: {contact}")
    print(f"{label}: {blocked}/{total} rays hit backing, {touching}/{len(blocks)-1} inserts touch both neighbours")
    return blocked == total and touching == len(blocks)-1


def station(a, b):
    for i in range(1, 10):
        for z in (1.3, 1.5, 2.0):
            yield a + (b-a)*i/10, z


def canal(a, b):
    for i in range(101):
        yield 54.43 + 5.67*i/100, (a+b)/2


front = boxes(FRONT, 13)
courses = [boxes(f"Enceinte • 61.0{n}", 1)[0] for n in range(35, 40)]
tests = [
    measure("Station", front, 0, FRONT_JOINTS, station),
    measure("Canal", courses, 2, CANAL_JOINTS, canal),
]
if "--" in sys.argv and "--require-contact" in sys.argv[sys.argv.index("--")+1:] and not all(tests):
    raise RuntimeError("The study requires both recessed backing and side contact")
