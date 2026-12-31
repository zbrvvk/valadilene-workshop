"""Compare nearby surfaces at identical camera rays across scenes 01, 04 and 08.

Ignore the boundaries of mist volumes. The backgrounds deliberately differ.
Take the same camera matrices and the same 4:3 crop from the workshop in
all three scenes. Check a finite grid of nearest geometric hits, including
foliage even where its material may be partially transparent.
"""
from collections import Counter
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ridge import _scene
from lamps import KERB, LEFT, RIGHT
from hill_iron import NAME


def view(camera, scene):
    eye = camera.matrix_basis.translation
    rot = camera.matrix_basis.to_3x3().normalized()
    tr,_,bl,tl = camera.data.view_frame(scene=scene)
    return eye, [(rot @ (tl+(tr-tl)*((x+.5)/800)+(bl-tl)*((y+.5)/600))).normalized()
                 for y in range(25,600,50) for x in range(25,800,50)]


def cast(scene, deps, eye, ray):
    start = eye.copy()
    for _ in range(10):
        distance = 55-(start-eye).length
        if distance<=0:
            return None
        hit,p,_,_,obj,_ = scene.ray_cast(deps,start,ray,distance=distance)
        if not hit:
            return None
        if obj.name.startswith(('LXXIX · Brume','LXXX · Brume','LXXX · Vapeur')):
            start = p+.001*ray
        else:
            return obj.name, (p-eye).length
    raise RuntimeError('Excess volume boundaries')


def main():
    town = _scene('01')
    assert bpy.context.scene==town and town.get('climb_study')
    fixtures = [KERB,NAME,'Beffroi • lacets | Paves',*RIGHT,
                *(LEFT+str(n)+'_'+str(i) for n in range(944,947) for i in range(2))]
    views = {}
    for label in ('173','102','179','060','075'):
        cam, = [o for o in town.objects if o.type=='CAMERA' and o.name.startswith(label+' ·')]
        views[label] = view(cam,town)
    views['study'] = view(_scene('04').camera,_scene('04'))
    baseline = {}
    for slot in ('01','04','08'):
        scene = _scene(slot)
        bpy.context.window.scene = scene
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        for name in fixtures:
            obj = scene.objects[name]
            assert obj==town.objects[name] and obj.visible_get() and not obj.hide_render,name
        for label,(eye,rays) in views.items():
            rows = [cast(scene,deps,eye,ray) for ray in rays]
            ref = baseline.setdefault(label,rows)
            diff = Counter()
            for a,b in zip(ref,rows,strict=True):
                if a!=b and (a is None or b is None or a[0]!=b[0] or abs(a[1]-b[1])>.0001):
                    diff[(a and a[0],b and b[0])]+=1
            print(slot,label,sum(row is not None for row in rows),'hits out of',len(rows),
                  'differences',sum(diff.values()),diff.most_common(4),flush=True)
    bpy.context.window.scene = town


if __name__=='__main__':
    main()
