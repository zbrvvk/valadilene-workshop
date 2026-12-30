import bpy
from mathutils import Vector
s=bpy.context.scene
def vec(v):
    return [round(float(x),4) for x in v]
for o in s.objects:
    if o.type=='CAMERA':
        print('POSE',o.name,vec(o.location),vec(o.rotation_euler),o.data.lens,o.data.shift_x,o.data.shift_y, o.data.clip_end)
    elif o.type=='LIGHT':
        print('LIGHT',o.name,o.data.type,vec(o.location),vec(o.rotation_euler),o.data.energy,vec(o.data.color),o.hide_render)
    elif o.type=='MESH' and o.visible_get() and not o.hide_render:
        points=[o.matrix_world @ Vector(p) for p in o.bound_box]
        lo=vec(map(min,zip(*points)))
        hi=vec(map(max,zip(*points)))
        if (hi[1]>-25 and lo[1]<3 and lo[0]<38 and hi[0]>-37 or 'lamp' in o.name.lower()) and hi[2]>0.25:
            print('FRONT',o.name,lo,hi,[m.name for m in o.data.materials if m][:6])
for n in s.world.node_tree.nodes:
    print('WORLD',n.name,n.type,[i.default_value for i in n.inputs if i.type=='VALUE'],getattr(n,'sun_elevation',''),getattr(n,'sun_rotation',''))
print('COLOR',s.view_settings.view_transform, s.view_settings.look,s.view_settings.exposure, s.render.engine)
