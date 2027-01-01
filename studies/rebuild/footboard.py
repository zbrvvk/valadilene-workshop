"""Square the seven rear treads of the locomotive in view 187.

Re-use the authored flight and keep both sockets in the cab. The handrail
bends at the cab and the landing are fixed. Dimensions are study values.
"""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import _islands
from climb_study import street_view
from station_name import write
from turn import _coords, _faces

FLAG = 'cab_footboard'
STEPS = 'LXIX · Ступени под аркой'
RAIL = 'LXIX · Наклонные поручни'
EDGE = 'LXIX · Окантовка тетив'
WING = 'LXIX · Отгиб под аркой'
ARCH = 'LXIX · Арка тамбура'
VIEWS = (
    ('Foot of the cab stairs',(-27.93,-95.73,2.86),(-30.47,-95.84,3.28),24.),
    ('Engine and carriage',(-27.76,-99.1,3.04),(-30.64,-95.12,3.82),28.),
)


def reframe(town):
    p = _coords(town.objects[STEPS])
    assert p.shape==(248,3) and np.allclose(p[4],[-30.25767,-96.12247,3.354],atol=.001)
    frame = np.array((p[4]-p[5],p[4]-p[7],p[4]-p[0]))
    assert np.allclose(np.linalg.norm(frame,axis=1),[.1752,.3493,.0422],atol=.001)
    angle = np.radians(43.)
    co,si = np.cos(angle),np.sin(angle)
    target = np.array([[co*.208,-si*.208,0.],[si*.44,co*.44,0.],[0.,0.,.042]])
    transform = np.linalg.solve(frame,target)
    centre = (p[4]+p[7])/2
    for k in (STEPS,EDGE,WING,RAIL):
        obj = town.objects[k]
        obj.data = obj.data.copy()
        a = _coords(obj)
        q = (a-centre)@transform+(-30.20,-96.318,3.354)
        if k==STEPS:
            # The existing landing and small web stay on the cab.
            q[232:] = a[232:]
            for j in range(6):
                # The lower lips stopped 2.5 mm above the next tread.
                back = q[24*j+16:24*j+24]
                back[back[:,2]<back[:,2].mean(),2] -= .006
        if k==RAIL:
            assert len(a)==768
            for j in (0,384):
                # Retain upper ten rings and the socket. The straight
                # stretch between bends spans rings 9 and 10.
                q[j+160:j+352] = a[j+160:j+352]
        if k==WING:
            # Blend the outside cheek into the adjacent flight.
            q[:18,:2] = q[:18,:2]*.54+a[:18,:2]*.46
        write(obj,q)


def parts(obj):
    p,f = _coords(obj),_faces(obj)
    return [BVHTree.FromPolygons(p,f[np.isin(f[:,0],g)],all_triangles=True)
            for g in _islands(obj.data)]


def verify(town):
    assert town[FLAG]=='CXIX'
    steps,rail,edge,wing,arch = [parts(town.objects[k]) for k in (STEPS,RAIL,EDGE,WING,ARCH)]
    assert (len(steps),len(rail),len(edge),len(wing))==(24,6,2,1)
    p = _coords(town.objects[STEPS])
    for j in range(7):
        t = steps[3*j]
        q = p[24*j:24*j+8]
        frame = np.array([q[4]-q[i] for i in (5,7,0)])
        assert np.allclose(frame@frame.T,np.diag(np.square([.208,.44,.042])),atol=.00002)
        assert abs(q[:,2].max()-(3.354-.161*j))<.0001
        assert t.overlap(steps[3*j+1])
        assert all(t.overlap(steps[i]) for i in (20,21))
        assert not t.overlap(wing[0])
        if j<6:
            riser = steps[3*j+2]
            assert riser.overlap(t) and riser.overlap(steps[3*j+3])
            gap = p[24*j+16:24*j+24,2].min()-p[24*j+24:24*j+32,2].max()
            assert -.0036<gap<-.0034
    assert steps[0].overlap(steps[22]) and steps[22].overlap(arch[3])
    for i in range(2):
        bar,top,foot = rail[3*i:3*i+3]
        side = steps[21-i]
        assert top.overlap(arch[0]) and top.overlap(bar)
        assert foot.overlap(side) and foot.overlap(bar)
        assert side.overlap(edge[1-i])
    assert wing[0].overlap(steps[20])
    print('Cab: 7 rectangular treads, 14 side contacts, 6 seated risers and 4 handrail ends.',flush=True)


def build(town):
    assert town.get('factory_threshold') and not town.get(FLAG)
    reframe(town)
    for v in VIEWS:
        street_view(v)
    town[FLAG] = 'CXIX'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXIX')
