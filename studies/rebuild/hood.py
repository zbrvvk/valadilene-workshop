"""Close the daylight slit where the mill hood meets the straight cornice."""
import sys
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from climb_study import street_view
from turn import _coords, _faces

FLAG = 'mill_hood'
IRON = 'Manufacture • façade de la rivière | fonteV'
SLATE = 'Manufacture • façade de la rivière | ardoise'
WEB = 'Mill · shaped closure above the cornice'
VIEWS = (('Rose window hood',(20.57,-46.61,12.75),(29.,-47.33,11.30),39.),)


def profile(town):
    wall = _coords(town.objects[SLATE])
    assert len(wall)==8
    u = wall[0,:2]-wall[1,:2]
    assert abs(np.linalg.norm(u)-30)<.001
    u /= np.linalg.norm(u)
    axes = np.array([u,[-u[1],u[0]]])
    zero = (2*wall[0,:2]+wall[1,:2])/3
    iron = _coords(town.objects[IRON])
    along,depth = ((iron[:,:2]-zero)@axes.T).T
    roof = (abs(along)<2)&(abs(depth+.39)<.003)&(iron[:,2]>13.10)
    strip = sorted(set(zip(along[roof].round(4),iron[roof,2].round(4))))
    assert len(strip)==8,strip
    x,h = np.array(strip).T
    top = float(iron[16:24,2].max())
    assert abs(top-13.239)<.001 and h[0]<top<h[1] and h[-1]<top<h[-2]
    # Two ends lap into the cap. The upper outline follows all seven
    # original planar facets. The bottom seats 14 mm into the existing beam.
    bottom = top-.014
    for i,j in ((0,1),(-1,-2)):
        x[i] += (x[j]-x[i])*(top-.004-h[i])/(h[j]-h[i])
        h[i] = top-.004
    return zero,axes,x,h,bottom


def make(town):
    zero,axes,x,h,bottom = profile(town)
    vertices,faces = [],[]
    for i,(a,z) in enumerate(zip(x,h)):
        for d in (-.11,-.035):
            xy = zero+np.array([a,d])@axes
            vertices.extend([(*xy,bottom),(*xy,z+.0006)])
        if i:
            n = 4*i
            for j,k in ((0,1),(1,3),(3,2),(2,0)):
                faces.append((n-4+j,n-4+k,n+k,n+j))
    faces.extend([(0,2,3,1),(n,n+1,n+3,n+2)])
    mesh = bpy.data.meshes.new(WEB)
    mesh.from_pydata(vertices,[],faces)
    base = town.objects[IRON]
    mesh.materials.append(base.data.materials[0])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    obj = bpy.data.objects.new(WEB,mesh)
    for s in base.users_scene:
        s.collection.objects.link(obj)


def verify(town):
    from gallery_rays import first_hit
    assert town[FLAG]=='CXVI'
    web = town.objects[WEB]
    assert set(web.users_scene)==set(town.objects[IRON].users_scene)
    bm = bmesh.new()
    bm.from_mesh(web.data)
    assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
    assert bm.calc_volume(signed=True)>0
    bm.free()
    zero,axes,x,h,bottom = profile(town)
    p = _coords(web)
    tree = BVHTree.FromPolygons(p,_faces(web),all_triangles=True)
    frame = town.objects[IRON]
    original = BVHTree.FromPolygons(_coords(frame),_faces(frame),all_triangles=True)
    count = 0
    for a in np.linspace(x[0],x[-1],143)[1:-1]:
        xy = zero+np.array([a,-.0725])@axes
        y = np.interp(a,x,h)
        if y<bottom+.020:
            continue
        for sign in (-1,1):
            start = Vector((*xy,(y+bottom+.014)*.5))
            axis = Vector((0,0,sign))
            outer = tree.ray_cast(start,axis,.5)[0]
            inner = original.ray_cast(start,axis,.5)[0]
            assert inner and outer and -.0001<(outer.z-inner.z)*sign<.015
        count += 1
    assert count>130
    cam, = (o for o in town.objects if o.name.startswith('067 ·') and o.type=='CAMERA')
    tr,br,bl,tl = cam.data.view_frame(scene=town)
    deps = bpy.context.evaluated_depsgraph_get()
    hits = 0
    for u in range(510,583):
        for v in range(16,31):
            d = (cam.matrix_world.to_3x3()@(tl+(tr-tl)*(u/800)+(bl-tl)*(v/600))).normalized()
            start = cam.matrix_world.translation+cam.data.clip_start*d
            first = first_hit(town,deps,start,d)
            assert first,(u,v)
            hits += first==WEB
    print('Mill hood',count,'sections, 1095 rays,',hits,'on the closure',flush=True)
    assert hits>0


def build(town):
    assert town.get('copper_cheeks') and not town.get(FLAG)
    make(town)
    street_view(VIEWS[0])
    town[FLAG] = 'CXVI'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXVI')
