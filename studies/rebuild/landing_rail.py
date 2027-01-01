"""Close the two turns of the workshop stair without moving the old treads.

The outer handrail previously stopped beyond the landing. The curved return
is a proposal using the existing endpoints and the adjacent gallery profile.
"""
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import _islands
from station_name import write
from climb_study import street_view
from turn import _coords, _faces

FLAG = 'shop_return'
STAIR = 'Halle • escalier | ferH'
TRIM = 'Halle • escalier | acier'
NEW = 'Mill · Handrail at the gallery turns'
VIEWS = (
    ('Over the handrail',(35.9909,-59.43,5.98),(35.9524,-57.814,5.13),19.),
    ('Above the landing',(35.1519,-56.2632,6.84),(35.6083,-58.0725,4.68),20.),
    ('Head of the stairs',(36.7088,-59.3142,5.86),(34.9733,-57.671,4.81),26.),
    ('From the first landing',(31.9435,-56.5986,3.39),(35.6829,-58.233,4.58),28.),
)
CO,SI = np.cos(.39),np.sin(.39)
AXES = np.array([[CO,-SI],[SI,CO]])
ORIGIN = np.array([31.,-57.])


def local(obj):
    p = _coords(obj)
    p[:,:2] = (p[:,:2]-ORIGIN)@AXES.T
    return p


def world(points):
    p = np.array(points,dtype=float)
    p[:,:2] = p[:,:2]@AXES+ORIGIN
    return p


class Castings:
    def __init__(self):
        self.vertices,self.faces,self.slots,self.shading = [],[],[],[]

    def face(self,ids,slot,soft=False):
        self.faces.append(ids)
        self.slots.append(slot)
        self.shading.append(soft)

    def rings(self,rings,slot,soft=True):
        n = len(rings[0])
        a = len(self.vertices)
        self.face(tuple(reversed(range(a,a+n))),slot)
        for i,ring in enumerate(rings):
            self.vertices.extend(ring)
            if i:
                for j in range(n):
                    u,v = a+j,a+(j+1)%n
                    self.face((u,v,v+n,u+n),slot,soft)
                a += n
        self.face(tuple(range(a,a+n)),slot)

    def rod(self,path,radius,slot=0):
        points = np.array(path)
        rings = []
        for i,p in enumerate(points):
            tangent = points[min(len(path)-1,i+1)]-points[max(i-1,0)]
            tangent /= np.linalg.norm(tangent)
            seed = (1,0,0) if abs(tangent[2])>.95 else (0,0,1)
            u = np.cross(seed,tangent)
            u /= np.linalg.norm(u)
            v = np.cross(tangent,u)
            rings.append([p+radius*(np.cos(t)*u+np.sin(t)*v) for t in np.arange(16)*np.pi/8])
        self.rings(rings,slot)

    def upright(self,x,y,base,top):
        self.rod([(x,y,base-.032),(x,y,top+.023)],.024)
        for z,h,r,slot in ((base+.011,.038,.055,0),(base+.04,.024,.038,1),
                            (top-.052,.019,.033,1),(top+.022,.018,.031,0)):
            self.rod([(x,y,z-h/2),(x,y,z+h/2)],r,slot)

    def add(self,town,name,source,trim):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(world(self.vertices).tolist(),[],self.faces)
        for k in (source,trim):
            mesh.materials.append(town.objects[k].data.materials[0])
        mesh.polygons.foreach_set('material_index',np.array(self.slots,np.int32))
        mesh.polygons.foreach_set('use_smooth',np.array(self.shading,np.bool_))
        mesh.update()
        obj = bpy.data.objects.new(name,mesh)
        for s in town.objects[source].users_scene:
            s.collection.objects.link(obj)


def fit(town):
    c = Castings()
    # The landing used to cover 126.5 mm of the last 228 mm tread.
    # Move just the leading edge and close the strip on the wall side.
    stair = town.objects[STAIR]
    groups = list(_islands(stair.data))
    p = local(stair)
    end = np.array(groups[221])
    cut = end[p[end,0]<4.5]
    assert len(cut)==4 and np.allclose(p[cut,0],4.4873,atol=.0002)
    p[cut,0] = 4.606
    q = _coords(stair)
    q[cut] = world(p[cut])
    stair.data = stair.data.copy()
    write(stair,q)
    # A narrow continuation of the landing carries the last outer post.
    lip = [(4.612,1.073),(5.116,1.073),(5.002,1.195),(4.612,1.195)]
    c.rings([[(x,y,z) for x,y in lip] for z in (4.391,4.5575)],0,False)
    for y in (.16361,1.13761):
        c.upright(4.71581,y,4.5575,5.5138)
    c.upright(4.984,1.13761,4.5575,5.536)
    for a,b,r in ((4.636,4.638,.014),(5.0948,5.056,.017),(5.5138,5.557,.023)):
        c.rod([(4.71581,1.13761,a),(4.940,1.13761,(a+b)/2),
               (4.993,1.132,(a+b)/2),(5.037,1.104,(a+b)/2),
               (5.407,.731,b),(5.445,.698,b),(5.486,.692,b)],r)
    # Join the inside ends of the two inclined runs at the half landing.
    c.upright(1.13781,1.39561,1.793,2.669)
    c.upright(1.190,1.13761,1.793,2.669)
    for z,r in ((2.25,.017),(2.669,.023)):
        c.rod([(1.145,1.39561,z),(1.113,1.39,z),(1.087,1.361,z),
               (1.078,1.311,z),(1.078,1.205,z),(1.098,1.165,z),
               (1.141,1.13761,z),(1.267,1.13761,z)],r)
    strip = [(4.484,-.747),(4.61,-.747),(4.61,.136),(4.484,.136)]
    c.rings([[(x,y,z) for x,y in strip] for z in (4.391,4.5573)],0,False)
    c.add(town,NEW,STAIR,TRIM)


def bodies(obj):
    p,f = local(obj),_faces(obj)
    def make(g):
        return BVHTree.FromPolygons(p,f[np.isin(f[:,0],g)],all_triangles=True)
    return make,list(_islands(obj.data))


def verify(town):
    assert town[FLAG]=='CXXI'
    source,patch = town.objects[STAIR],town.objects[NEW]
    assert set(patch.users_scene)==set(source.users_scene)
    old,gs = bodies(source)
    new,parts = bodies(patch)
    trees = [new(g) for g in parts]
    # Components have to reach existing material by triangle contact.
    main = BVHTree.FromPolygons(local(source),_faces(source),all_triangles=True)
    connected = {i for i,t in enumerate(trees) if main.overlap(t)}
    while True:
        more = {j for j,u in enumerate(trees) if j not in connected
                and any(u.overlap(trees[i]) for i in connected)}
        if not more:
            break
        connected |= more
    assert len(connected)==len(parts),set(range(len(parts)))-connected
    width = local(source)[gs[221],0].min()-local(source)[gs[107],0].min()
    assert .219<width<.221
    for i in (41,42,114,115,111,112,113,221,223):
        part = old(gs[i])
        assert any(part.overlap(t) for t in trees),i
    for j in (16,17,18):
        assert trees[j].overlap(old(gs[223])),j
    # Test a 50 cm strip at each tread, including all old and new hardware.
    surfaces = [main,BVHTree.FromPolygons(local(patch),_faces(patch),all_triangles=True)]
    samples = 0
    for x,y,z,n,dx in ((3.31781,1.88261,.0295,10,-.218),(1.25981,.65061,1.8075,16,.216)):
        for i in range(n):
            for dy in np.linspace(-.25,.25,9):
                pt = Vector((x+dx*i,y+dy,z+i*.1778+.03))
                assert main.ray_cast(pt,Vector((0,0,-1)),.04)[0]
                for tree in surfaces:
                    assert not tree.ray_cast(pt,Vector((0,0,1)),1.9)[0],(i,pt,tree.ray_cast(pt,Vector((0,0,1)),1.9)[0])
                samples += 1
    print('Gallery stair: joined',len(connected),'pieces, checked',samples,'tread samples.',flush=True)


def build(town):
    assert town.get('platform_edge') and not town.get(FLAG)
    fit(town)
    for v in VIEWS:
        street_view(v)
    town[FLAG] = 'CXXI'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXI')
