"""Hash Blender transforms, camera settings, mesh topology and material indices."""
import hashlib
import bpy
import numpy as np


def fingerprint(exclude=None, skip_objects=()):
    digest = hashlib.sha256()
    def add(*fields):
        digest.update((repr(fields) + '\n').encode())
    for obj in sorted(bpy.data.objects, key=lambda x: x.name):
        if obj.name in skip_objects:
            continue
        add(obj.name, obj.type, getattr(obj.data, 'name', None),
            tuple(obj.location), tuple(obj.rotation_euler), tuple(obj.scale),
            obj.hide_viewport, obj.hide_render, obj.visible_camera)
        if obj.type == 'CAMERA':
            d = obj.data
            add(d.lens, d.shift_x, d.shift_y, d.clip_start, d.clip_end,
                d.sensor_width, d.sensor_height, d.sensor_fit)
    for mesh in sorted(bpy.data.meshes, key=lambda x: x.name):
        if mesh == exclude or (isinstance(exclude, (list, tuple)) and mesh in exclude):
            continue
        add(mesh.name, [m.name if m else None for m in mesh.materials])
        for attr, prop, width, dtype in (
            ('vertices', 'co', 3, np.float32), ('edges', 'vertices', 2, np.int32),
            ('loops', 'vertex_index', 1, np.int32), ('polygons', 'loop_start', 1, np.int32),
            ('polygons', 'material_index', 1, np.int32),
        ):
            data = getattr(mesh, attr)
            add(attr, prop, len(data))
            arr = np.empty(len(data) * width, dtype=dtype)
            data.foreach_get(prop, arr)
            digest.update(arr)
    return digest.hexdigest()


