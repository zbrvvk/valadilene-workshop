"""Find the first mesh across the right side of 063 and in three nearby views.

Run in the saved scene 01 with Blender 4.3.2. These are geometric hits.
A glass pane counts as a hit even if the render lets light through it.
No objects are hidden or moved.
"""
from collections import Counter

import bpy

BOILER = 'Aile de la chaufferie'
HALL = 'Passage couvert • verrière'


def first_hit(scene,deps,start,ray):
    for _ in range(10):
        ok,point,_,_,obj,_ = scene.ray_cast(deps,start,ray,distance=80)
        if not ok:
            return ''
        if ('Brume' not in obj.name and 'Vapeur' not in obj.name
                and obj.display_type not in ('WIRE','BOUNDS')
                and not obj.hide_render and obj.visible_camera):
            return obj.name
        start = point + ray*.001
    return ''


def sample(scene,deps,code):
    camera, = (o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(code+' ·'))
    corners = camera.data.view_frame(scene=scene)
    dx,dy = corners[0]-corners[3],corners[2]-corners[3]
    assert abs(dx.length/dy.length-4/3)<.0001
    pose = camera.evaluated_get(deps).matrix_world
    rotation = pose.to_3x3().normalized()
    left = 20 if code=='063' else 0
    hits = Counter()
    for j in range(5,18):
        for i in range(left,32):
            u,v = (i+.5)/32,(j+.5)/24
            ray = (rotation @ (corners[3]+u*dx+v*dy)).normalized()
            start = pose.translation+ray*camera.data.clip_start
            hits[first_hit(scene,deps,start,ray)] += 1
    assert sum(hits.values())==13*(32-left)
    counts = tuple(sum(n for k,n in hits.items() if k.startswith(prefix))
                   for prefix in (BOILER,HALL,'Passerelle'))
    print(code,'samples',sum(hits.values()),'boiler wing / gallery / bridge family',counts,flush=True)
    return counts


def check():
    scene = bpy.context.scene
    assert scene.name.startswith('01 ') and scene.get('estate_walks')
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    a,b,c,d = [sample(scene,deps,key) for key in ('063','064','065','067')]
    assert a[0]>78 and b[0]>0
    assert a[1]>0 and b[1]>0 and c[1]==d[1]==0
    assert a[2]==b[2]==0 and c[2]>0 and d[2]>0


if __name__=='__main__':
    check()
