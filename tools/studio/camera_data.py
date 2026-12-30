"""Measure the 4:3 camera frames of the unmodified public Blender file."""
import bpy
import json
from mathutils import Vector

def vec(v):
    return [round(float(q),6) for q in v]

def describe(scene, obj):
    d=obj.data
    basis=obj.matrix_world.to_quaternion()
    frame=d.view_frame(scene=scene)
    target=sum(frame,Vector())/4.0
    return dict(scene=scene.name[:2],object=obj.name,
                location_m=vec(obj.matrix_world.translation),
                center_ray=vec((basis@target).normalized()),
                lens_mm=round(d.lens,6),type=d.type,
                clip_m=[round(d.clip_start,5),round(d.clip_end,5)],
                shift=[round(d.shift_x,6),round(d.shift_y,6)],
                frame_rays=[vec((basis@v).normalized()) for v in frame])

def measure():
    views={}
    for scene in sorted(bpy.data.scenes,key=lambda x:x.name):
        bpy.context.window.scene=scene
        bpy.context.view_layer.update()
        for obj in scene.objects:
            if obj.type!='CAMERA' or (obj.name.startswith('179 ') != scene.name.startswith('04 ')):
                continue
            key=obj.name[:3]
            assert key not in views and key.isdigit()
            views[key]=describe(scene,obj)
    assert len(views)==60
    return dict(sorted(views.items()))

if __name__=='__main__':
    for key,view in measure().items():
        print('CAMERA_DATA',key,json.dumps(view,sort_keys=True,ensure_ascii=False))
