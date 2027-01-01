"""Count direct lines of sight to eight individual uprights in scene 01."""
import sys
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from portico import centres, coordinates, DETAILS, POSTS


def sees(scene,deps,eye,target):
    ray = (target-eye).normalized()
    for _ in range(10):
        ok,p,_,_,obj,_ = scene.ray_cast(deps,eye,ray,distance=(target-eye).length)
        if not ok:
            return False
        if ('Brume' in obj.name or 'Vapeur' in obj.name or obj.hide_render
                or not obj.visible_camera or obj.display_type in ('WIRE','BOUNDS')):
            eye = p+ray*.001
            continue
        return obj.name in (*DETAILS,POSTS) and (p-target).length<.24
    return False


def check(scene):
    assert scene.name.startswith('01 ') and scene.get('factory_portico')
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    origin,axes = coordinates(scene)
    rows = centres(scene)@axes+origin
    for code in ('065','066','067'):
        cam, = (o.evaluated_get(deps) for o in scene.objects
                if o.type=='CAMERA' and o.name.startswith(code+' ·'))
        counts = []
        for x,y in rows.reshape(-1,2):
            n = 0
            for z in (.40,1.50,3.50):
                target = Vector((x,y,z))
                u,v,d = world_to_camera_view(scene,cam,target)
                if cam.data.clip_start<d<cam.data.clip_end and 0<=u<=1 and 0<=v<=1:
                    n += sees(scene,deps,cam.matrix_world.translation,target)
            counts.append(n)
        print(code,counts[:4],counts[4:],sum(counts),flush=True)


if __name__=='__main__':
    check(bpy.context.scene)
