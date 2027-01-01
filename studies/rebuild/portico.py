"""Study the two intermediate pairs of posts at the factory entrance.

The two front and two wall posts, the curved hood, deck and bridge retain
their original meshes. Span divisions are a proposal from view 066.
"""
import sys
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import _islands
from climb_study import street_view
from turn import _coords, _faces

FLAG = 'factory_portico'
POSTS = 'Mill · intermediate pillars'
FRAME = 'Manufacture • auvent | fonteV'
DECK = 'Manufacture • auvent | dalleV'
SLATE = 'Manufacture • façade de la rivière | ardoise'
DETAILS = (FRAME,'Manufacture • auvent | cuivreV','Rivière • relief | canon',
           'Rivière • relief | acier','Rivière • relief | cuivre')
VIEWS = (
    ('Factory threshold',(24.24,-46.24,1.56),(28.68,-47.31,1.84),24.),
    ('Between the pillars',(26.45,-46.87,1.34),(28.03,-48.92,1.90),22.),
)


def coordinates(town):
    wall = _coords(town.objects[SLATE])
    u = (wall[0,:2]-wall[1,:2])/30
    assert abs(np.linalg.norm(u)-1)<.00001
    origin = (2*wall[0,:2]+wall[1,:2])/3
    return origin,np.array([u,[-u[1],u[0]]])


def local(obj,origin,axes):
    p = _coords(obj)
    p[:,:2] = (p[:,:2]-origin)@axes.T
    return p


def centres(town):
    origin,axes = coordinates(town)
    source = town.objects[FRAME]
    p = local(source,origin,axes)
    # Four long shafts. Do not infer post positions from the outer mouldings.
    stems = []
    for g in _islands(source.data):
        if len(g)==36 and abs(np.ptp(p[g,2])-2.96)<.0001:
            stems.append(p[g,:2].mean(0))
    assert len(stems)==4
    sides = np.array(sorted(stems,key=lambda pt:(round(pt[0],3),-pt[1]))).reshape(2,2,2)
    assert np.allclose(sides[:,:,0],[[-1.912]*2,[1.912]*2],atol=.001)
    assert np.allclose(sides[:,:,1],[2.0184,.079],atol=.001)
    return np.stack([sides[:,0]*(1-v)+sides[:,1]*v for v in (0,1/3,2/3,1)],axis=1)


def column(town,centre):
    origin,axes = coordinates(town)
    vertices,faces,slots,smooth = [],[],[],[]
    # Select only the front column and its own rings, studs and flutes.
    # Exclude the eave bracket, the adjacent beam and the door surround.
    for slot,key in enumerate(DETAILS):
        obj = town.objects[key]
        p = local(obj,origin,axes)
        assert len(obj.data.materials)==1 and not obj.data.uv_layers
        remap = {}
        for g in _islands(obj.data):
            q = p[g]
            delta = q[:,:2]-centre
            if np.max(abs(delta[:,0]))>.217 or np.max(abs(delta[:,1]))>.14:
                continue
            if q[:,2].min()<.08 or q[:,2].max()>3.815:
                continue
            if slot==2 and len(g)!=72:
                continue
            remap.update({v:len(vertices)+i for i,v in enumerate(g)})
            vertices.extend(np.column_stack([delta,q[:,2]]))
        assert remap,key
        for f in obj.data.polygons:
            if f.vertices[0] in remap:
                faces.append(tuple(remap[i] for i in f.vertices))
                slots.append(slot)
                smooth.append(f.use_smooth)
    return np.array(vertices),faces,slots,smooth


def add(town):
    origin,axes = coordinates(town)
    rows = centres(town)
    sample,polys,ids,soft = column(town,rows[1,0])
    verts,faces = [],[]
    for centre in rows[:,1:3].reshape(-1,2):
        n = len(verts)
        p = sample.copy()
        p[:,:2] = (p[:,:2]+centre)@axes+origin
        verts.extend(p.tolist())
        faces.extend(tuple(n+i for i in f) for f in polys)
    mesh = bpy.data.meshes.new(POSTS)
    mesh.from_pydata(verts,[],faces)
    for k in DETAILS:
        mesh.materials.append(town.objects[k].data.materials[0])
    mesh.polygons.foreach_set('material_index',np.array(ids*4,np.int32))
    mesh.polygons.foreach_set('use_smooth',np.array(soft*4,np.bool_))
    mesh.update()
    obj = bpy.data.objects.new(POSTS,mesh)
    for s in town.objects[FRAME].users_scene:
        s.collection.objects.link(obj)


def verify(town):
    assert town[FLAG]=='CXVII'
    obj = town.objects[POSTS]
    assert set(obj.users_scene)==set(town.objects[FRAME].users_scene)
    origin,axes = coordinates(town)
    def tree(key):
        o = town.objects[key]
        return BVHTree.FromPolygons(local(o,origin,axes),_faces(o),all_triangles=True)
    beam,deck,post = [tree(k) for k in (FRAME,DECK,POSTS)]
    rows = centres(town)
    pts = local(obj,origin,axes)
    gap = 2*np.min(abs(pts[:,0]))
    assert gap>3.39
    contacts = []
    for row in rows:
        for j,(x,y) in enumerate(row):
            part = post if j in (1,2) else beam
            for z in (.42,1.50,2.85,3.48):
                hit = part.ray_cast(Vector((x-.32,y,z)),Vector((1,0,0)),.64)[0]
                assert hit and abs(hit.x-x)<.18
            if part==beam:
                continue
            for dx,dy in ((0,0),(.046,0),(-.046,0),(0,.05),(0,-.05)):
                foot = Vector((x+dx,y+dy,-.18))
                top = Vector((x+dx,y+dy,4.08))
                up,down = Vector((0,0,1)),Vector((0,0,-1))
                ground = deck.ray_cast(Vector((foot.x,foot.y,.22)),down,.30)[0]
                bottom = post.ray_cast(foot,up,.32)[0]
                crown = post.ray_cast(top,down,.44)[0]
                underside = beam.ray_cast(Vector((top.x,top.y,3.55)),up,.24)[0]
                assert ground and bottom and crown and underside
                assert .004<ground.z-bottom.z<.010
                assert underside.z<crown.z<3.831
                contacts.append((ground.z-bottom.z,crown.z-underside.z))
    assert len(contacts)==20
    print('Portico: 8 shafts, 20 contact pairs. Inner width',round(gap,4),
          'm. Bay depths',np.round(np.abs(np.diff(rows[0,:,1])),4),flush=True)


def build(town):
    assert town.get('mill_hood') and not town.get(FLAG)
    add(town)
    for v in VIEWS:
        street_view(v)
    town[FLAG] = 'CXVII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXVII')
