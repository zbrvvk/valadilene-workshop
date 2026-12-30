"""Extend only the east return of the wall, where it is visible in view 173."""
import bpy
from mathutils import Vector


def extend():
    # The west end is not constrained by a second camera. Keep it short.
    for i in range(10):
        template = bpy.data.objects['Enceinte • 61' + (f'.{i:03d}' if i else '')]
        a = max((template.matrix_basis @ Vector(v)).x for v in template.bound_box)
        width = 6.20 - a
        for j in range(4):
            item = template.copy()
            item.name = f'Wall · bridge approach · {j+1}.{i:02d}'
            item.location.x = a + width * ((j + .5) / 4)
            item.scale.x *= width / (4 * 1.35)
            for c in template.users_collection:
                c.objects.link(item)


def clean_links(town):
    # The old overview had directly linked copies of retired station parts
    # and all three poses of the gate. Use only the current surface layer.
    changed = set()
    active = {o for o in town.objects if o.visible_get() and not o.hide_render
              and o.visible_camera and o.type in ('MESH','FONT','SURFACE','CURVE')}
    shared = bpy.data.collections['Map · Shared town surfaces']
    for obj in list(shared.objects):
        if obj not in active:
            shared.objects.unlink(obj)
            changed.add(obj.name)
    print('Removed inactive overview links', len(changed))
    return changed
