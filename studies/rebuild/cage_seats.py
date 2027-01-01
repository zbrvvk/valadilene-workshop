"""Proposed supports for the caged ladder on the mill gallery."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from landing_rail import Castings, STAIR, bodies, local
from turn import _faces
from climb_study import street_view

FLAG = 'ladder_seats'
LADDER = 'Halle • échelle à crinoline | '
RAILS = LADDER+'acierMat'
RUNGS = LADDER+'bronzeH'
BRICK = 'LXXXII · Parement de la galerie'
WALL = 'Halle • maçonnerie | briqueH'
PIPE = 'Halle • nourrice de la galerie | ferH'
NEW = 'Mill · Ladder shoes and wall ties'
X = (16.16081,16.72681)
Y = -1.1864
LEVELS = tuple(4.815+.276*n for n in (1,6,13,18))
VIEWS = (
    ('Foot of the ladder',(46.0563,-62.9295,5.01),(45.8912,-64.278,4.76),22.),
    ('The end of the gallery',(44.5807,-62.2581,5.92),(46.1865,-64.2696,5.52),20.),
    ('The ladder cage',(45.2399,-61.2857,7.79),(45.9059,-64.2948,7.08),19.),
    ('The last hoop',(47.0954,-63.216,9.48),(45.58,-64.1933,9.46),23.),
)


def plate(c,x0,x1,y0,y1,z0,z1,corner=.006,slot=0):
    r = corner
    outline = ((x0+r,y0),(x1-r,y0),(x1,y0+r),(x1,y1-r),
               (x1-r,y1),(x0+r,y1),(x0,y1-r),(x0,y0+r))
    c.rings([[(x,y,z) for x,y in outline] for z in (z0,z1)],slot,False)


def fit(town):
    c = Castings()
    # Two bearers tie the infill to the gallery and the masonry.
    plate(c,16.021,16.867,-1.481,-.892,4.514,4.557,.024)
    for x in X:
        plate(c,x-.065,x+.065,-1.557,-.866,4.397,4.52)
        plate(c,x-.103,x+.103,Y-.106,Y+.106,4.553,4.579,.025)
        c.rod([(x,Y,4.572),(x,Y,4.619)],.061)
        c.rod([(x,Y,4.609),(x,Y,4.625)],.065,1)
        for dx in (-.072,.072):
            for dy in (-.073,.073):
                c.rod([(x+dx,Y+dy,4.576),(x+dx,Y+dy,4.591)],.014,1)
    # Seat wall ties between rungs, leaving the pipe at 7.85 m clear.
    for z in LEVELS:
        for x in X:
            plate(c,x-.067,x+.067,-1.493,-1.428,z-.109,z+.109,.007)
            c.rod([(x,-1.456,z),(x,Y-.008,z)],.029)
            c.rod([(x,Y,z-.037),(x,Y,z+.037)],.051,1)
            for dz in (-.071,.071):
                c.rod([(x,-1.556,z+dz),(x,-1.416,z+dz)],.013,1)
    c.add(town,NEW,RAILS,RUNGS)


def tree(obj):
    return BVHTree.FromPolygons(local(obj),_faces(obj),all_triangles=True)


def verify(town):
    assert town[FLAG]=='CXXII'
    obj,rails = town.objects[NEW],town.objects[RAILS]
    assert set(obj.users_scene)==set(rails.users_scene)
    make,groups = bodies(obj)
    pieces = [make(g) for g in groups]
    assert len(pieces)==57
    rail,legs = bodies(rails)
    assert len(legs)==2
    deck = tree(town.objects[STAIR])
    wall,face = tree(town.objects[WALL]),tree(town.objects[BRICK])
    shell = tree(obj)
    assert not shell.overlap(tree(town.objects[PIPE]))
    assert not shell.overlap(tree(town.objects[RUNGS]))
    assert pieces[0].overlap(deck)
    for j,x in enumerate(X):
        leg = rail(legs[1-j])
        q = local(rails)[legs[1-j]]
        assert np.allclose(q.mean(0)[:2],(x,Y),atol=.0001)
        assert not deck.ray_cast(Vector((x,Y,4.57)),Vector((0,0,-1)),.4)[0]
        block,shoe,socket,rim,*bolts = pieces[1+8*j:9+8*j]
        assert block.overlap(deck) and block.overlap(wall)
        assert block.overlap(pieces[0]) and shoe.overlap(pieces[0])
        assert all(shoe.overlap(t) for t in bolts+[leg,socket])
        assert socket.overlap(rim) and rim.overlap(leg)
        for level,z in enumerate(LEVELS):
            i = 17+5*(2*level+j)
            pad,arm,band,a,b = pieces[i:i+5]
            assert pad.overlap(face) and pad.overlap(arm)
            assert all(t.overlap(pad) and t.overlap(wall) for t in (a,b))
            assert arm.overlap(band) and band.overlap(leg)
            assert arm.ray_cast(Vector((x,-1.33,z+.05)),Vector((0,0,-1)),.04)[0]
    for z in 4.677+.276*np.arange(21):
        for x in np.linspace(X[0]+.073,X[1]-.073,11):
            assert not shell.ray_cast(Vector((x,-.65,z)),Vector((0,-1,0)),.68)[0]
    print('Gallery ladder: two supported shoes, eight wall ties, 21 clear rungs.',flush=True)


def build(town):
    assert town.get('shop_return') and not town.get(FLAG)
    fit(town)
    for v in VIEWS:
        street_view(v)
    town[FLAG] = 'CXXII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXII')
