"""Capture static source poses for compare.py. Run once per reopened file.

blender -b --disable-autoexec input.blend --python-exit-code 1 -P probe.py -- before.json
"""
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector
import numpy as np


@lru_cache(None)
def world(obj):
    # Hidden and inactive scenes can have stale evaluated world matrices.
    # This file uses static object parenting, including one linked bin detail.
    if obj.constraints or obj.animation_data or (obj.parent and obj.parent_type != 'OBJECT'):
        raise ValueError(f'Unsupported non-static transform on {obj.name}')
    if obj.parent:
        return world(obj.parent) @ obj.matrix_parent_inverse @ obj.matrix_basis
    return obj.matrix_basis.copy()


@lru_cache(None)
def mesh_state(data):
    """Fingerprint local vertices, topology and face material indices."""
    digest = sha256()
    center = Vector()
    for items, prop, dtype, dim in (
        (data.vertices, 'co', 'f', 3),
        (data.edges, 'vertices', 'i', 2),
        (data.loops, 'vertex_index', 'i', 1),
        (data.polygons, 'loop_start', 'i', 1),
        (data.polygons, 'material_index', 'i', 1),
    ):
        values = np.empty(len(items) * dim, dtype=dtype)
        items.foreach_get(prop, values)
        digest.update(len(items).to_bytes(8, 'little'))
        digest.update(values)
        if prop == 'co' and len(items):
            xyz = values.reshape(-1, 3)
            center = Vector((xyz.max(axis=0) + xyz.min(axis=0)) * 0.5)
    return digest.hexdigest(), center


def capture(obj, scenes):
    mat = world(obj)
    data = obj.data
    local_center = Vector()
    props = {
        'type': obj.type,
        'parent': obj.parent.name if obj.parent else None,
        'scenes': sorted(s.name for s in scenes),
        'visibility': [obj.hide_render, obj.hide_viewport, obj.visible_camera],
        'modifiers': [m.type for m in obj.modifiers],
        'materials': [slot.material.name if slot.material else None for slot in obj.material_slots],
    }
    rays = {}
    if obj.type == 'MESH':
        props['mesh'], local_center = mesh_state(data)
    if obj.type == 'LIGHT':
        props['light'] = {k: getattr(data, k) for k in (
            'type', 'energy', 'angle', 'shadow_soft_size', 'size', 'size_y', 'shape',
            'spot_size', 'spot_blend', 'use_shadow', 'use_nodes', 'spread') if hasattr(data, k)}
        props['light']['color'] = list(data.color)
    if obj.type == 'CAMERA':
        props['camera'] = {k: getattr(data, k) for k in (
            'type', 'sensor_fit', 'sensor_width', 'sensor_height', 'lens', 'ortho_scale',
            'shift_x', 'shift_y', 'clip_start', 'clip_end')}
        for scene in scenes:
            corners = list(data.view_frame(scene=scene))
            props.setdefault('frames', {})[scene.name] = [list(p) for p in corners]
            # A shifted perspective camera does not aim its center pixel down local -Z.
            directions = [sum(corners, Vector()) / 4, *corners]
            if data.type == 'ORTHO':
                directions = [Vector((0, 0, -1))]
            rays[scene.name] = [list((mat.to_3x3().normalized() @ p).normalized())
                                for p in directions]
    return {'matrix': [list(row) for row in mat], 'center': list(mat @ local_center),
            'rays': rays, 'props': props}


def main():
    out, = sys.argv[sys.argv.index('--') + 1:]
    links = {obj: [] for obj in bpy.data.objects}
    for scene in bpy.data.scenes:
        for obj in scene.objects:
            links[obj].append(scene)
    result = {o.name: capture(o, scenes) for o, scenes in links.items()}
    Path(out).write_text(json.dumps(result, ensure_ascii=False, allow_nan=False), encoding='utf8')
    print('Recorded', len(result), 'objects across', len(bpy.data.scenes), 'scenes.')


if __name__ == '__main__':
    main()
