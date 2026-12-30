"""Re-seat the redundant row of rear cobbles on the bend beyond the ladder.

From 183, the hedge and the paired firs stand between the path and the house.
Keep them there and use the existing walk to Allée.010. The line of cobbles is
an interpretation of the bend, not a surveyed connection to the maze.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from turn import COBBLES, LAWN, _coords, _faces, _sample

LANE = 'Allée.011'
KERBS = ('Bordure.022', 'Bordure.023')
FIR = '183 · Sapins • vallée.945'
OLD = 'Source · '


def _preserve(obj, reserve):
    if obj.parent or obj.modifiers or obj.data.shape_keys or OLD+obj.name in bpy.data.objects:
        raise ValueError('Expected original static mesh ' + obj.name)
    old = obj.copy()
    old.name = OLD+obj.name
    reserve.objects.link(old)


def _write(obj, points):
    inv = np.linalg.inv(np.asarray(obj.matrix_basis))
    local = points @ inv[:3,:3].T + inv[:3,3]
    obj.data.vertices.foreach_set('co',local.astype(np.float32).ravel())
    obj.data.update()


def _earlier_bend(reserve):
    # The early release predates the turn in LXXXV. Reproduce its four
    # measured cross-sections, including the mitres and low branch clearance.
    objects = bpy.context.scene.objects
    if len(objects[LANE].data.vertices) == 16:
        return set()
    centers = np.array([[-61,-78.40],[-64.30,-80.02],[-73.65,-80.02],[-76,-78.40]])
    half = np.array([.915,.775,.775,.915])
    across = np.array([[0,1],[-.17997/.775,1],[.24125/.775,1],[0,1]])
    faces = [(0,3,2,1),(12,13,14,15)]
    for j in (0,4,8):
        for a in range(j,j+4):
            b = j+(a+1)%4
            faces.append((a,b,b+4,a+4))
    for key,side in [(LANE,0),(KERBS[0],-1),(KERBS[1],1)]:
        obj = objects[key]
        if len(obj.data.vertices) != 8 or len(obj.data.materials) != 1:
            raise ValueError('Unexpected early garden path')
        _preserve(obj,reserve)
        near = centers + across * (side*half)[:,None]
        r = across * (np.full(4,.051) if side else half)[:,None]
        lo,hi = (-.068,.044) if side else (-.114,.028)
        points = []
        for p,q in zip(near+r,near-r):
            points.extend([(*p,lo),(*q,lo),(*q,hi),(*p,hi)])
        mesh = bpy.data.meshes.new('Garden · '+key)
        mesh.materials.append(obj.data.materials[0])
        mesh.from_pydata([(0,0,0)]*len(points),[],faces)
        obj.data = mesh
        _write(obj,np.array(points))
    obj = objects[FIR]
    p = _coords(obj)
    if len(p)!=4812 or abs(p[:,1].min()+80.581)>.002:
        raise ValueError('Unexpected early fir')
    _preserve(obj,reserve)
    obj.data = obj.data.copy()
    p[:,1] += np.maximum(-78.5-p[:,1],0)*.67*np.clip((4.5-p[:,2])/1.7,0,1)
    _write(obj,p)
    return {LANE,*KERBS,FIR}


def _spots():
    # Follow the clear portion of the existing slab. Its outside edge
    # meets the foot of the ridge near x=-70.
    controls = np.array([
        [-73.71,-79.56],[-73.29,-79.65],[-72.65,-79.68],[-71.85,-79.66],
        [-70.57,-79.63],[-69.90,-79.63],[-69.40,-79.65],[-68.50,-79.78],
        [-67.00,-79.94],[-65.10,-80.00],[-64.68,-79.99],[-64.32,-79.93],
        [-63.91,-79.78],[-61.86,-78.81],[-61.57,-78.62],[-61.38,-78.39],
        [-61.27,-78.10],
    ])
    s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(controls,axis=0),axis=1))]
    t = np.linspace(0,s[-1],59)
    points = np.column_stack([np.interp(t,s,q) for q in controls.T])
    tangent = np.gradient(points,axis=0)
    normal = tangent[:,::-1]*[-1,1]/np.linalg.norm(tangent,axis=1)[:,None]
    spots = (points[:,None,:]+normal[:,None,:]*np.array([-.225,0,.225])[None,:,None])
    return spots.reshape(-1,2)+np.random.default_rng(1183).uniform(-.011,.011,(177,2))


def _centers(p):
    return p[:,:27:3,:2].mean(1)


def _place(source):
    c = _centers(source)
    radius = np.linalg.norm(source[:,:,:2]-c[:,None,:],axis=2).max(1)
    replace = (c[:,0]>-75.18)&(c[:,1]>-77.66)
    if len(c)!=519 or replace.sum()!=177:
        raise ValueError('Unexpected cobble layout')
    order = np.flatnonzero(replace)[np.argsort(c[replace,0],kind='stable')]
    spots = _spots()
    gap = np.linalg.norm(spots[:,None,:]-spots[None,:,:],axis=2)
    np.fill_diagonal(gap,np.inf)
    reach = np.minimum(radius[order],gap.min(1)*.5-.004)
    out = source.copy()
    local = source[order,:,:2]-c[order,None,:]
    out[order,:,:2] = spots[:,None,:]+local*(reach/radius[order])[:,None,None]
    return out,replace


def _blocks(prefix=''):
    return np.vstack([_coords(bpy.data.objects[prefix+k]).reshape(-1,28,3) for k in COBBLES])


def _surface(keys):
    verts,faces = [],[]
    for k in keys:
        obj = bpy.context.scene.objects[k]
        v = _coords(obj)
        tri = _faces(obj)
        xyz = v[tri]
        keep = (xyz.min(1)<[-60,-51.6,1.96]).all(1)&(xyz.max(1)>[-80,-81,-.06]).all(1)
        if keep.any():
            faces.extend((tri[keep]+len(verts)).tolist())
            verts.extend(v.tolist())
    return BVHTree.FromPolygons(verts,faces,all_triangles=True)


def check():
    source = _blocks(OLD)
    expected,moved = _place(source)
    p = _blocks()
    assert np.abs(p-expected).max()<.00003
    c = _centers(p)
    r = np.linalg.norm(p[:,:,:2]-c[:,None,:],axis=2).max(1)
    gap = np.linalg.norm(c[:,None,:]-c[None,:,:],axis=2)-r[:,None]-r[None,:]
    np.fill_diagonal(gap,np.inf)
    assert gap[moved].min()>.005
    # Verify that the stones land on the slab, not on the hedge or ridge.
    base = _surface([LANE,'Allée.010'])
    for x,y in p[moved,:27:3,:2].reshape(-1,2):
        hit = base.ray_cast((x,y,.09),(0,0,-1),.1)[0]
        if hit is None or not .011<hit.z<.029:
            raise ValueError(('Off garden path',x,y))
    # Sample a 90 cm strip through the bend to the junction with Allée.010.
    # Include the outer ridge, hedge, ladder and trees. Ignore short grass.
    floor = [LANE,'Allée.010',LAWN,'Crête 1',*KERBS,*COBBLES]
    obstacles = [k for k in bpy.context.scene.objects.keys() if k.startswith(
        ('Manoir • jardin • lierre','Manoir • jardin • ramure','Manoir • échelle',
         '183 · Sapins','183 · Manoir'))]
    surface = _surface(floor+obstacles)
    guide = np.array([
        [-79.1,-76.77],[-77.30,-76.89],[-76,-77.13],[-74.65,-78.86],
        [-73.70,-79.62],[-71.40,-79.62],[-69.93,-79.55],[-69.60,-79.57],
        [-69.10,-79.665],[-68,-79.76],[-66.20,-79.98],[-64.35,-80],
        [-61.74,-78.66],[-61.51,-78.39],[-61.26,-77.98],[-61.05,-77.49],[-61,-76.9],
    ])
    pts,n = _sample(guide,.04)
    highest = 0
    for d in np.linspace(-.45,.45,19):
        hits = [surface.ray_cast((x,y,1.95),(0,0,-1),2)[0] for x,y in pts+n*d]
        if any(h is None or h.z<0 or h.z>.11 for h in hits):
            raise ValueError('Obstruction or missing surface at the garden bend')
        highest = max(highest,float(np.abs(np.diff([h.z for h in hits])).max()))
    assert highest<.065
    print('Rear bend: cobbles moved',int(moved.sum()),'maximum sampled step (m)',round(highest,4))


def build(reserve):
    edits = _earlier_bend(reserve)
    blocks,_ = _place(_blocks())
    i = 0
    for k in COBBLES:
        obj = bpy.context.scene.objects[k]
        _preserve(obj,reserve)
        obj.data = obj.data.copy()
        size = len(obj.data.vertices)//28
        _write(obj,blocks[i:i+size].reshape(-1,3))
        i += size
    bpy.context.view_layer.update()
    check()
    return edits | set(COBBLES)
