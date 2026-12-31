"""What hides the far left lamp from the hotel?

Run with a CV or CVI model open in scene 01. Each ray starts at the camera
centre and passes through the centre of a pixel on the 800 by 600 grid.
The denominator includes only pixels whose ray hits the four glass meshes
of that standard when viewed in isolation. Opaque here means a mesh hit.
Leaf transparency, depth of field, glare and atmospheric extinction do not
enter this geometric test.
"""
from collections import Counter
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mill_rays import project


def silhouette(obj):
    # Isolate the four panes on the eastern end, hotel side of the road.
    points = [obj.matrix_world @ v.co for v in obj.data.vertices]
    keep = {i for i,p in enumerate(points) if p.x>20 and p.y>-8}
    assert len(keep)==48
    faces = [tuple(f.vertices) for f in obj.data.polygons if f.vertices[0] in keep]
    assert {v for f in faces for v in f} == keep
    return [points[i] for i in sorted(keep)], BVHTree.FromPolygons(points,faces)


def first(scene,deps,eye,direction,limit):
    start = eye.copy()
    for _ in range(10):
        hit,pt,_,_,obj,_ = scene.ray_cast(deps,start,direction,distance=limit-(start-eye).length)
        if not hit:
            raise ValueError('Lost a ray through the lamp')
        if obj.name.startswith(('LXXX · Brume','LXXX · Vapeur')):
            start = pt+.001*direction
            continue
        return obj.name
    raise ValueError('Could not exit volume boundaries')


def count(scene,camera,glass):
    vertices,mesh = silhouette(glass)
    deps = bpy.context.evaluated_depsgraph_get()
    eye = camera.matrix_basis.translation
    rot = camera.matrix_basis.to_3x3()
    tr,_,bl,tl = camera.data.view_frame(scene=scene)
    cols,rows = zip(*(project(camera,scene,p) for p in vertices))
    hits = Counter()
    for u in range(int(min(cols)),int(max(cols))+1):
        for v in range(int(min(rows)),int(max(rows))+1):
            assert 0<=u<800 and 0<=v<600
            ray = rot @ (tl + (tr-tl)*((u+.5)/800) + (bl-tl)*((v+.5)/600))
            ray.normalize()
            distance = mesh.ray_cast(eye,ray)[3]
            if distance is not None:
                hits[first(scene,deps,eye,ray,distance+.05)] += 1
    print(camera.name, 'glass first', hits[glass.name], 'of', sum(hits.values()),
          'projected samples', hits.most_common(), flush=True)


def landmarks(scene,camera):
    """Check the same seven columns as bridge_grade and the mill_rays boss."""
    rail = scene.objects['Pont • voûte | fonte']
    points = [rail.matrix_world @ v.co for v in rail.data.vertices]
    xy = [project(camera,scene,p) for p in points]
    edges = [(xy[i],xy[j]) for i,j in (e.vertices[:] for e in rail.data.edges)
             if max(points[i].y,points[j].y)<-8.19]
    errors = []
    for x,y in zip(range(240,361,20), (365,353,346,347,352,366,381)):
        top = min(v+(x-u)*(b-v)/(a-u) for (u,v),(a,b) in edges if (u<=x)!=(a<=x))
        errors.append(abs(top-y))
    boss = scene.objects['Manufacture • tour des eaux | cuivreV']
    centre = sum((boss.matrix_world @ v.co for v in boss.data.vertices),
                 Vector()) / len(boss.data.vertices)
    u,v = project(camera,scene,centre)
    print(camera.name, 'mean vertical rail error (px)',round(sum(errors)/len(errors),2),
          'mill boss (px)',round(u,1),round(v,1),'PC estimate 608 105',flush=True)


def main():
    scene = bpy.context.scene
    assert scene.name.startswith('01 ') and scene.get('climb_study')
    bpy.context.view_layer.update()
    street = next(s for s in bpy.data.scenes if s.name.startswith('08 '))
    original, = [o for o in scene.objects if o.type=='CAMERA' and o.name.startswith('173 ·')]
    glass = scene.objects['Pont • réverbères | lampePont']
    assert street.objects[glass.name]==glass
    # A third position can be tested without editing either saved camera.
    trial = original.copy()
    trial.data = original.data.copy()
    trial.name = 'Pavement trial'
    trial.location = (-3.6,-2.653482,1.75)
    trial.rotation_euler = (1.627231,0.,-2.095123)
    trial.data.lens = 35.20622
    scene.collection.objects.link(trial)
    bpy.context.view_layer.update()
    for camera in (original,street.objects['Street · Hotel corner'],trial):
        count(scene,camera,glass)
        landmarks(scene,camera)
    # Leave the trial active for a subsequent still render in this process.
    scene.camera = trial


if __name__=='__main__':
    main()
