"""Recess the cut rail ends into the uprights at the gallery crossing."""
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from landing_rail import STAIR, local, world, bodies
from station_name import write
from turn import _coords, _faces
from climb_study import street_view

FLAG = 'gallery_crossing'
GALLERY = 'Halle • galerie haute | '
LOWER = GALLERY+'acierMat'
SPINDLES = GALLERY+'ferH'
COLLARS = GALLERY+'acier'
CROSS = 'Ligne • liaison haute | Usine • '
BRIDGE = CROSS+'fer bleui'
LEFT,RIGHT = 10.05475,10.91878
Y = .6916
VIEWS = (
    ('Onto the catwalk',(40.8749,-61.6992,5.65),(40.8139,-60.1907,5.02),25.),
    ('Ends of the rails',(41.5122,-59.7674,5.48),(40.5951,-60.1548,5.296),29.),
    ('Under the crossing rail',(40.6278,-61.1089,4.97),(40.7165,-60.2696,4.736),24.),
    ('Back to the gallery',(41.7885,-58.4614,5.995),(40.9473,-60.3212,5.068),23.),
)


def rectangle(p,x0,x1,z0,z1):
    return ((p[:,0]>x0)&(p[:,0]<x1)&(np.abs(p[:,1]-Y)<.040)
            &(p[:,2]>z0)&(p[:,2]<z1))


def fit(town):
    for name in (STAIR,LOWER,SPINDLES,COLLARS):
        obj = town.objects[name]
        p = local(obj)
        initial = p.copy()
        if name in (STAIR,LOWER):
            for x,post in ((10.21281,LEFT),(10.88981,RIGHT)):
                end = rectangle(p,x-.0001,x+.0001,4.6,5.6)
                assert end.sum()==(135 if name==STAIR else 90)
                p[end,0] = post
        else:
            # Keep the last full spindle and its two collars together.
            out = rectangle(p,10.088,10.115,4.56,5.57)
            assert out.sum()==(12 if name==SPINDLES else 28)
            p[out,0] -= .120
        if name==SPINDLES:
            # Two short offcuts survived the original opening. Reuse
            # them as sockets at the last full spindle on either side.
            for x,to in ((10.38481,9.98081),(10.66881,10.95281)):
                stub = rectangle(p,x-.01,x+.01,4.56,4.6)
                assert stub.sum()==60
                p[stub,0] = to + 2*(p[stub,0]-x)
                p[stub,1] = Y + 2*(p[stub,1]-Y)
                p[stub,2] -= .014
        if name==STAIR:
            # The old central pin also projects a few mm above the deck.
            pin = rectangle(p,10.36,10.41,4.47,4.565)
            assert pin.sum()==90
            p[pin,0] -= .401
        changed = np.any(initial!=p,axis=1)
        mesh = _coords(obj)
        mesh[changed] = world(p[changed])
        obj.data = obj.data.copy()
        write(obj,mesh)


def tree(obj):
    return BVHTree.FromPolygons(local(obj),_faces(obj),all_triangles=True)


def verify(town):
    assert town[FLAG]=='CXXIII'
    bridge = town.objects[BRIDGE]
    build,parts = bodies(bridge)
    surfaces = {name:tree(town.objects[name]) for name in
                (STAIR,LOWER,SPINDLES,COLLARS,BRIDGE,CROSS+'semelle')}
    for target,index in ((LEFT,78),(RIGHT,61)):
        post = build(parts[index])
        for name,heights in ((LOWER,(4.638,4.734,4.807)),(STAIR,(5.056,5.403,5.557))):
            src = town.objects[name]
            p,f = local(src),_faces(src)
            for z in heights:
                edge = rectangle(p,target-.0001,target+.0001,z-.019,z+.019)
                assert edge.sum()>12
                rail = BVHTree.FromPolygons(p,f[edge[f].any(1)],all_triangles=True)
                assert post.overlap(rail),(name,target,z)
    # Test a 780 mm wide opening. Include the lowest 40 mm where
    # two short remnants of the old railing used to stand.
    count = 0
    for x in np.linspace(10.097,10.877,157):
        for y in np.linspace(.56,.84,29):
            pt = Vector((x,y,4.559))
            for name,surface in surfaces.items():
                assert not surface.ray_cast(pt,Vector((0,0,1)),1.90)[0],(name,pt)
            assert any(surfaces[k].ray_cast(pt,Vector((0,0,-1)),.055)[0]
                       for k in (STAIR,BRIDGE,CROSS+'semelle')),(x,y)
            count += 1
    print('Gallery crossing: 10 ends seated, 780 mm opening,',count,'probes.',flush=True)


def build(town):
    assert town.get('ladder_seats') and not town.get(FLAG)
    fit(town)
    for v in VIEWS:
        street_view(v)
    town[FLAG] = 'CXXIII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXIII')
