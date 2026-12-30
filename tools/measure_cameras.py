"""Measure the 4:3 camera frames of the unmodified public Blender file."""
import bpy
import json
from mathutils import Vector

def vec(v):
    return [round(float(q),6) for q in v]

def describe(scene, obj):
    d=obj.data
    assert obj.parent is None and not obj.constraints and not obj.animation_data
    # In background mode an inactive scene may still have the identity world matrix.
    # These are static unparented objects. The basis includes delta transforms.
    transform = obj.matrix_basis.copy()
    basis = transform.to_quaternion()
    assert (transform.translation-obj.location).length < 0.00001
    frame=d.view_frame(scene=scene)
    target=sum(frame,Vector())/4.0
    return dict(scene=scene.name[:2],object=obj.name,
                location_m=vec(transform.translation),
                center_ray=vec((basis@target).normalized()),
                lens_mm=round(d.lens,6),type=d.type,
                clip_m=[round(d.clip_start,5),round(d.clip_end,5)],
                shift=[round(d.shift_x,6),round(d.shift_y,6)],
                frame_rays=[vec((basis@v).normalized()) for v in frame])

def measure():
    views={}
    for scene in sorted(bpy.data.scenes,key=lambda x:x.name):
        if scene.name in ('05 · Town plan', '06 · Factory and station'):
            continue  # Linked inspection views have their own orthographic cameras.
        bpy.context.window.scene=scene
        scene.frame_set(scene.frame_current)
        bpy.context.view_layer.update()
        for obj in scene.objects:
            if obj.type!='CAMERA' or (obj.name.startswith('179 ') != scene.name.startswith('04 ')):
                continue
            key=obj.name[:3]
            assert key not in views and key.isdigit()
            views[key]=describe(scene,obj)
    assert len(views)==60
    return dict(sorted(views.items()))

if __name__ == '__main__':
    from pathlib import Path
    from math import isclose

    def compare(real, expected, key):
        if isinstance(expected, dict):
            assert real.keys() == expected.keys(), key
            for field in expected:
                compare(real[field], expected[field], key + '.' + field)
        elif isinstance(expected, list):
            assert len(real) == len(expected), key
            for i, (left, right) in enumerate(zip(real, expected)):
                compare(left, right, f'{key}[{i}]')
        elif isinstance(expected, (float, int)):
            assert isclose(real, expected, abs_tol=0.00001), key
        else:
            assert real == expected, key

    poses = measure()
    expected = Path(__file__).resolve().parents[1] / 'docs' / 'cameras.json'
    compare(poses, json.loads(expected.read_text(encoding='utf8')), 'cameras')
    print('All 60 reference camera poses match the v84.1 and v84.2 catalogue.')
