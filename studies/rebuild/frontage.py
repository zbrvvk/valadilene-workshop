"""Extend only the east return of the wall, where it is visible in view 173."""
import bpy
from mathutils import Vector


def extend():
    # The west end is not constrained by a second camera. Keep it short.
    for i in range(10):
        template = bpy.data.objects['Enceinte • 61' + (f'.{i:03d}' if i else '')]
        a = max((template.matrix_basis @ Vector(v)).x for v in template.bound_box)
        width = 8.56 - a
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


def end_pier():
    """Wall silhouette at the river end in 173. Dimensions are estimates."""
    from math import sin, cos, pi
    vertices, faces, slots = [], [], []
    def prism(x, y, bottom, top, size, upper, slot, corners=4, phase=0):
        base = len(vertices)
        for z, (w,d) in ((bottom,size),(top,upper)):
            for j in range(corners):
                a = phase + 2*pi*j/corners
                vertices.append((x+w*cos(a), y+d*sin(a), z))
        faces.append(tuple(base+j for j in reversed(range(corners))))
        faces.append(tuple(base+j+corners for j in range(corners)))
        for j in range(corners):
            k=(j+1)%corners
            faces.append((base+j,base+k,base+k+corners,base+j+corners))
        slots.extend([slot]*(corners+2))

    def square(x, y, z, h, w, d, mat, taper=0):
        r = 2**-.5
        prism(x, y, z, z+h, (w*r,d*r), ((w-taper)*r,(d-taper)*r), mat, 4, pi/4)
    x,y = 8.92, -16.54
    square(x,y,-.07,.34,1.39,1.37,0,.08)
    for i in range(12):
        w=1.28 - i*.039
        square(x,y,.27+i*.222,.225,w,w,1 if i%2 else 0,.038)
    square(x,y,2.93,.09,.93,.93,0)
    square(x,y,3.02,.11,.94,.94,0,-.16)
    square(x,y,3.13,.09,1.23,1.23,0)
    for u in (-.32,0,.32):
        square(x+u,y+.20,3.21,.24,.105,.105,2)
    # Roadside posts stop before the seat and leave the gate apron clear.
    for i in range(11):
        post = -5.2 + i*1.12
        prism(post,-15.72,-.055,.31,(.059,.059),(.055,.055),2,8)
        prism(post,-15.72,.307,.335,(.066,.066),(.064,.064),2,8)
    name = 'Wall · river pier and posts'
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    for key in ('Pile -1 | ashlar','Pile -1 | ochre','061 · Левый фонарь · чугун'):
        data.materials.append(bpy.data.objects[key].material_slots[0].material)
    for f,slot in zip(data.polygons,slots):
        f.material_index = slot
    data.update()
    item=bpy.data.objects.new(name,data)
    model=bpy.data.objects['Enceinte • 61']
    for collection in model.users_collection:
        collection.objects.link(item)
    item.color=model.color
    mod=item.modifiers.new('Edge wear','BEVEL')
    mod.width=.009
    mod.segments=2
    mod.harden_normals=True
    return item
