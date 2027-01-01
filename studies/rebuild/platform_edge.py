"""Bring the wheel-side flight towards the platform without moving the cab."""
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import _islands
from climb_study import street_view
from footboard import parts, STEPS, WING, EDGE
from station_name import write
from turn import _coords, _faces

FLAG = 'platform_edge'
RUN = 'L · Подножки'
BARS = 'L · Поручни тамбура'
PLATE = 'LXVIII · Стенки подножек'
CHEEK = 'LXXI · Тетивы входа'
TRIM = 'LXXI · Кант подножки'
WEB = 'LXXI · Пластины за ступенями'
FENDER = 'LXVIII · Крылья у ступеней'
KERB = 'Parvis • dallage du quai | kerbS'
CAP = 'Quais • Dalle grise'
PIN = 'Quais • Bronze'
IRON = 'Quais • Fonte patinée'
WHEEL = 'LXXVI · Завальцовка бандажа'
VIEWS = (
    ('Platform edge',(-28.9,-99.55,3.55),(-29.83,-95.55,2.75),34.),
    ('Boarding the train',(-27.60,-95.3,3.50),(-30.3,-95.66,3.14),24.),
    ('Along the footboards',(-29.10,-92.58,2.70),(-29.83,-95.43,2.87),28.),
)


def coping(town):
    for k,n in ((KERB,184),(PIN,616),(CAP,352),(IRON,352)):
        obj = town.objects[k]
        p = _coords(obj)
        # A different group of grey slabs belongs to the station terrace.
        mask = (p[:,0]>-29.35)&(p[:,0]<-29.20)&(p[:,1]<-82.4)&(p[:,1]>-122.4)
        assert mask.sum()==n,(k,mask.sum())
        if k!=KERB:
            for g in _islands(obj.data):
                assert not mask[g].any() or mask[g].all()
        p[mask,0] -= .17
        if k==PIN:
            # The old bronze studs started half a millimetre above the cap.
            p[mask,2] -= .0015
        obj.data = obj.data.copy()
        write(obj,p)


def incline(town):
    for k in (RUN,BARS,PLATE,CHEEK,TRIM,WEB):
        obj = town.objects[k]
        a = _coords(obj)
        for i,g in enumerate(_islands(obj.data)):
            if a[g,0].max()<-31:
                continue
            assert a[g,0].min()>-31
            if k==RUN and 6<=i<=40:
                # Each tread, its front lip and five strips move as one unit.
                dx = .1*(4-(i-6)//7)
            else:
                dx = np.clip((3.336-a[g,2])/.244,0.,4.)*.1
                if k==PLATE and i in (0,2):
                    # The two back edges stay on the vertical apron.
                    dx[a[g,0]<-30.29] = 0.
            a[g,0] += dx
        obj.data = obj.data.copy()
        write(obj,a)


def verify(town):
    assert town[FLAG]=='CXX'
    run,side,wall,bars,wing = [parts(town.objects[k]) for k in (RUN,CHEEK,PLATE,BARS,FENDER)]
    p = _coords(town.objects[RUN])
    groups = list(_islands(town.objects[RUN].data))
    for j in range(5):
        i = 6+7*j
        top = p[groups[i]]
        assert abs(top[:,2].max()-(2.384+.244*j))<.0001
        assert abs(top[:,0].max()-(-29.68-.10*j))<.0001
        assert all(run[i].overlap(run[i+t]) for t in range(1,7))
        assert all(run[i].overlap(side[t]) for t in (0,2))
    for i in range(2):
        assert wall[2*i].overlap(wing[5*(1-i)])
        assert bars[6*i].overlap(wall[2*i])
    kerb,cap,pin,iron = [town.objects[k] for k in (KERB,CAP,PIN,IRON)]
    def bvh(o):
        return BVHTree.FromPolygons(_coords(o),_faces(o),all_triangles=True)
    deck,strip,bronze,lip = map(bvh,(kerb,cap,pin,iron))
    seats = 0
    posts = _coords(pin)
    for g in _islands(pin.data):
        a = posts[g]
        if a[:,0].min()>-29.4:
            continue
        x,y = a[:,:2].mean(0)
        hit = strip.ray_cast(Vector((x,y,2.18)),Vector((0,0,-1)),.055)[0]
        assert hit and .0008<hit.z-a[:,2].min()<.0012
        seats += 1
    assert seats==88
    assert deck.overlap(strip) and deck.overlap(lip)
    lead = p[groups[7]][:,0].max()
    gaps = []
    for y in np.linspace(-95.265,-94.63,24):
        origin = Vector((lead,y,2.15))
        h = strip.ray_cast(origin,Vector((1.,0.,0.)),.3)[0]
        assert h and .188<h.x-lead<.193
        gaps.append(h.x-lead)
    for k in (RUN,BARS,PLATE,CHEEK,TRIM,WEB,FENDER,STEPS,WING,EDGE,WHEEL):
        obj = town.objects[k]
        assert _coords(obj)[:,0].max()<_coords(iron)[:,0].min()-.055,k
    print('Platform: 5 treads and 30 trims, 88 stud seats, 24 horizontal gap samples',
          round(1000*min(gaps),2),'mm',flush=True)


def build(town):
    assert town.get('cab_footboard') and not town.get(FLAG)
    coping(town)
    incline(town)
    for v in VIEWS:
        street_view(v)
    town[FLAG] = 'CXX'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXX')
