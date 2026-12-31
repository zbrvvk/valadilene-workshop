"""Fit the upper two flights of the stored ladder to the rear garden cart.

Scene 01 keeps the low ladder. Scene 08 exposes the extended study, using
the same cart, dormer and cameras. Distances are in world metres.
"""
import sys
from pathlib import Path
from math import radians, sin, cos

import bpy
import bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import _islands
from turn import _coords, _faces
from climb_study import street_view

FLAG = 'dormer_ladder'
NAME = 'Dormer · extension'
PREFIX = 'Manoir • échelle déployée | '
BASE = 'Manoir • échelle • chariot | '
PLANK = 'Grenier • Palier de la lucarne'
GROUND = 'Manoir • jardin • chemin | pelouseArriere'
EYE = (-81.16,-82.02,1.694)
A, B = radians(71.82),radians(-5.27)
DIR = Vector((cos(A)*cos(B),sin(A)*cos(B),sin(B)))
VIEWS = (
    ('Cart and garden door',EYE,tuple(Vector(EYE)+10*DIR),64.75),
    ('Dormer landing',(-81.22,-76.12,10.80),(-79.013,-73.889,9.638),42.),
)


def street():
    return next(s for s in bpy.data.scenes if s.name.startswith('08 '))


def spine(z,upper):
    return (-78.802-.036*(z-3.643)/6, -74.803+.095*(z-3.643)+.052*upper)


def extension(town):
    vertices,faces,slots,mats = [],[],[],[]
    def box(x0,x1,y0,y1,z0,z1,slot):
        n = len(vertices)
        vertices.extend([(x,y,z) for z in (z0,z1) for y in (y0,y1) for x in (x0,x1)])
        for f in ((0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)):
            faces.append(tuple(n+i for i in f))
            slots.append(slot)

    for slot,part in enumerate(('etainEchelle','plombLucarne','bronzeM')):
        src = town.objects[PREFIX+part]
        assert not src.visible_get()
        mats.append(src.data.materials[0])
        pts = _coords(src)
        remap = {}
        for group in _islands(src.data):
            p = pts[group].copy()
            lo,hi = p[:,2].min(),p[:,2].max()
            # Leave the stored base and its rungs intact in the reserve.
            if hi<3.85 and not (slot==1 and 3.18<lo<3.2):
                continue
            upper = lo>6.24 and (hi>6.55 or (slot==1 and lo<6.32))
            if hi-lo<.15 and slot!=1:
                upper = (lo+hi)*.5>6.44
            z = p[:,2]
            cx,cy = spine(z,upper)
            p[:,0] += cx+78.802
            p[:,1] += cy-(-74.1765+.118*(z-9.461))
            remap.update({i:len(vertices)+j for j,i in enumerate(group)})
            vertices.extend(p.tolist())
        for f in src.data.polygons:
            if f.vertices[0] in remap:
                faces.append(tuple(remap[i] for i in f.vertices))
                slots.append(slot)

    for side in (-1,1):
        for z in (3.245,3.808):
            x,y = spine(z,False)
            xx = sorted((x+side*.166,-78.802+side*.215))
            yy = -74.7245+.118*(z-3.6434)
            box(xx[0]-.013,xx[1]+.013,y-.014,yy+.015,z-.021,z+.021,1)
        for z in (6.32,6.468):
            x,y = spine(z,False)
            cx = x+side*.157
            box(cx-.022,cx+.022,y-.008,y+.060,z-.015,z+.015,1)
        x,y = spine(9.576,True)
        cx = x+side*.148
        # Short steel shoes rest on the last plank, inside its side edges.
        box(cx-.024,cx+.024,y-.017,-74.079,9.536,9.556,1)
        box(cx-.018,cx+.018,y-.014,y+.013,9.549,9.588,2)

    mesh = bpy.data.meshes.new(NAME)
    mesh.from_pydata(vertices,[],faces)
    for material in mats:
        mesh.materials.append(material)
    mesh.polygons.foreach_set('material_index',np.array(slots,np.int32))
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    new = bpy.data.objects.new(NAME,mesh)
    street().collection.objects.link(new)


def joints(obj,cart):
    """Use actual triangles, including collars and pins, to check attachments."""
    pts = _coords(obj)
    groups = list(_islands(obj.data))
    index = np.empty(len(pts),dtype=int)
    for i,g in enumerate(groups):
        index[g] = i
    faces = _faces(obj)
    ids = index[faces[:,0]]
    def tree(p,f):
        return BVHTree.FromPolygons(p,f,all_triangles=True,epsilon=.00002)
    full = tree(pts,faces)
    edges = [set() for g in groups]
    for a,b in full.overlap(full):
        i,j = ids[a],ids[b]
        if i!=j:
            edges[i].add(j)
            edges[j].add(i)
    rails = {i for i,g in enumerate(groups) if np.ptp(pts[g,2])>3}
    for i,g in enumerate(groups):
        if len(g)==28:
            assert len(edges[i]&rails)==2, ('Rung ends',i,edges[i])
    roots = {ids[i] for i,j in full.overlap(tree(_coords(cart),_faces(cart)))}
    assert len(roots)>=4
    reached = set(roots)
    work = list(roots)
    while work:
        here = work.pop()
        work.extend(edges[here]-reached)
        reached.update(edges[here])
    missing = set(range(len(groups)))-reached
    print('Dormer contacts',len(roots),'at cart, connected parts',len(reached),
          'unattached',sorted(missing),flush=True)
    assert not missing


def verify(town):
    assert town[FLAG]=='CXIV'
    obj = street().objects[NAME]
    assert not obj.hide_render and list(obj.users_scene)==[street()]
    assert all(not town.objects[PREFIX+k].visible_get()
               for k in ('bronzeM','etainEchelle','plombLucarne'))
    p = _coords(obj)
    groups = [p[g] for g in _islands(obj.data)]
    rails = [q for q in groups if np.ptp(q[:,2])>3]
    rungs = [q for q in groups if len(q)==28]
    heights = np.array(sorted(q[:,2].mean() for q in rungs))
    print('Dormer ladder',len(rails),'rails and',len(rungs),'rungs',heights.round(3),flush=True)
    assert len(rails)==4 and len(rungs)==20
    assert np.max(abs(np.diff(np.r_[3.6434,heights])-.29))<.04
    def surface(key):
        source = town.objects[key]
        return BVHTree.FromPolygons(_coords(source),_faces(source),all_triangles=True)
    wood = surface(PLANK)
    shoes = [q for q in groups if len(q)==8 and abs(q[:,2].min()-9.536)<.0001]
    assert len(shoes)==2
    for shoe in shoes:
        for x in (shoe[:,0].min(),shoe[:,0].max()):
            for y in (-74.130,-74.085):
                hit = wood.ray_cast(Vector((x,y,9.61)),Vector((0,0,-1)),.10)[0]
                assert hit and abs(hit.z-shoe[:,2].min())<.0001
    joints(obj,town.objects[BASE+'tole'])
    ground = surface(GROUND)
    wheels = _coords(town.objects[BASE+'ferForgé'])
    low = wheels[wheels[:,2]<.013]
    sections = set()
    for x,y,z in low:
        hit = ground.ray_cast(Vector((x,y,.10)),Vector((0,0,-1)),.15)[0]
        assert hit and abs(hit.z-z)<.0002
        sections.add((x<-78.8,y<-75.2))
    assert len(sections)==4
    print('Four wheel contacts and eight bearing samples on the dormer landing',flush=True)


def seat_cart(town):
    """Some source histories have the whole cart 12.58 mm above the lawn."""
    from station_name import write
    lawn = town.objects[GROUND]
    tree = BVHTree.FromPolygons(_coords(lawn),_faces(lawn),all_triangles=True)
    wheels = _coords(town.objects[BASE+'ferForgé'])
    gaps = []
    for left in (True,False):
        for back in (True,False):
            group = wheels[((wheels[:,0]<-78.8)==left)&((wheels[:,1]<-75.2)==back)]
            x,y,z = group[group[:,2].argmin()]
            hit = tree.ray_cast(Vector((x,y,.15)),Vector((0,0,-1)),.30)[0]
            assert hit
            gaps.append(z-hit.z)
    assert np.ptp(gaps)<.0002
    delta = float(np.mean(gaps))
    print('Cart gap in mm',round(delta*1000,3),flush=True)
    if abs(delta)<.0002:
        return
    assert abs(delta-.01258)<.0002
    parts = [o for o in town.objects if o.name.startswith(
        (BASE,'Manoir • échelle • tuyauterie | '))]
    assert len(parts)==9
    for obj in parts:
        assert obj.parent is None and obj.type=='MESH'
        p = _coords(obj)
        obj.data = obj.data.copy()
        p[:,2] -= delta
        write(obj,p)


def build(town):
    assert town.get('mill_perspective') and not town.get(FLAG)
    seat_cart(town)
    extension(town)
    for view in VIEWS:
        street_view(view)
    cam = street().objects['Street · '+VIEWS[0][0]]
    cam.data.shift_x,cam.data.shift_y = .023,-.101
    town[FLAG] = 'CXIV'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXIV')
