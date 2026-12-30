"""Restore clipped conifers and join the rock finish at the east bend.

Run after slope and approach. Refit the repeated stem profile to surviving
vertices before adding missing faces. The cap on the right and the branch
spreads are estimates. Keep the service gap between the two northern trees.
All positions are in metres, in the placed town frame.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

import slope
from slope import _coords, _faces, _write, _object

PATH = 'chemin des sources'
EDGE = 'frontière de la forêt'
STONE = (PATH, EDGE, 'terre des rochers', 'versant')
WOOD = 'Pont • virage | écorce'
TIPS = 'Pont • virage | aiguilles'
OLD = 'Prior · '
# The three stems have 5, 48 and 54 vertices left in the cut sections.
# x, y, z, section rise, radius. Fit residual on each ring is checked below.
PATCHES = (
    ((34.982003,-2.363611,1.897184,1.181342,.227467), (7043,7048), -.38),
    ((36.129002,-3.999823,2.383060,.988244,.208666), (7406,7413,7422,7436,7454), .46),
    ((39.232002,-12.308000,3.799244,1.610653,.366033), (17391,17405,17418,17429,17438,17445), 0.),
)
NORTHERN = (0,1188,2376,3564,4752,5940,8148,9292,10480,11668,12856,14044)
SOUTHERN = ((15232,7),(16193,8),(18087,7),(19051,8))


def _save(obj,reserve):
    if OLD+obj.name in bpy.data.objects:
        raise ValueError('Already adjusted ' + obj.name)
    prior = obj.copy()
    prior.name = OLD+obj.name
    reserve.objects.link(prior)
    obj.data = obj.data.copy()


def _detach(obj,count):
    # A pair of isolated needle cards and a single paper-thin stone face
    # survived beyond the cut. Neither has a supporting branch or rock.
    p,f = _coords(obj),_faces(obj)
    remove = (p[:,0]>39.51)&(p[:,1]<-8.)
    if (remove[f].any(1)!=remove[f].all(1)).any() or remove[f].all(1).sum()!=count:
        raise ValueError('Unexpected island in ' + obj.name)
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.flatnonzero(remove)],context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def _schist(family,edit):
    # Merge the normal field across duplicated source seams. Assign the
    # existing material by complete rock, keeping the distant hills intact.
    stone,moss = [_object(family,m) for m in ('roc','mousse')]
    a,b = _coords(stone),_coords(moss)
    p = np.vstack((a,b))
    t = np.vstack((_faces(stone),_faces(moss)+len(a)))
    keys,group = np.unique(p.round(4),axis=0,return_inverse=True)
    group = group.ravel()
    face = group[t]
    labels = np.arange(len(keys))
    while True:
        old = labels.copy()
        np.minimum.at(labels,face,labels[face].min(1)[:,None])
        labels = labels[labels]
        if np.array_equal(old,labels):
            break
    selected = np.zeros(len(labels),bool)
    selected[labels[(keys[:,0]>25)&(keys[:,1]>-17.)]] = True
    mask = selected[labels[face[:,0]]]
    if edit:
        accum = np.zeros_like(keys)
        raw = slope._cross(p,t)
        for j in range(3):
            np.add.at(accum,face[mask,j],raw[mask])
        accum /= np.maximum(np.linalg.norm(accum,axis=1),1.e-10)[:,None]
    material = bpy.data.materials[slope.STONE]
    m = 0
    for obj in (stone,moss):
        data = obj.data
        n = len(data.polygons)
        assert n==len(data.loop_triangles)
        take = mask[m:m+n]
        if edit:
            data.materials.append(material)
            data.polygons.foreach_set('material_index',take.astype(np.int32))
            # Preserve existing split normals on the untouched islands.
            local = np.empty((len(data.loops),3),np.float32)
            data.corner_normals.foreach_get('vector',local.ravel())
            loops = np.empty(len(data.loops),np.int32)
            data.loops.foreach_get('vertex_index',loops)
            ids = group[loops+(0 if obj==stone else len(a))]
            chosen = selected[labels[ids]]
            local[chosen] = accum[ids[chosen]] @ np.asarray(obj.matrix_basis)[:3,:3]
            data.normals_split_custom_set(local.tolist())
            data.update()
        assert len(data.materials)==2 and data.materials[1]==material and data.has_custom_normals
        slots = np.empty(n,np.int32)
        data.polygons.foreach_get('material_index',slots)
        assert np.array_equal(slots,take)
        m += n
    return int(mask.sum())


def _soil():
    # Bed the stems on the final outcrops and the lower road cut.
    objects = bpy.context.scene.objects
    parts = [_object(k,m) for k in STONE for m in ('roc','mousse')]
    parts.extend(objects[k] for k in ('Sol.004','East approach · road cut'))
    vertices,faces = [],[]
    for obj in parts:
        p,t = _coords(obj),_faces(obj)
        faces.extend((t+len(vertices)).tolist())
        vertices.extend(p.tolist())
    return BVHTree.FromPolygons(vertices,faces,all_triangles=True)


def _gap(tree,ring):
    points = np.vstack([ring.mean(0),*[ring+(np.roll(ring,1,axis=0)-ring)*t for t in np.arange(8)/8]])
    return max(z-tree.ray_cast((x,y,20),(0,0,-1),30)[0].z for x,y,z in points)


def _profile(reference,values):
    # Preserve the winding, tilt, taper and lateral bend of the intact
    # eight-section donor. Only the base, height and girth vary by tree.
    x,y,z,h,r = values
    donor = reference[:160].reshape(-1,10,3)[[0,1,3,5,7,9,11,13,15]]
    center = donor.mean(1)
    radius = np.linalg.norm(donor[:,0]-center,axis=1)
    radius *= r/radius[0]
    center -= center[0]
    center[:,2] = h*np.arange(9)
    center += [x,y,z]
    d = np.diff(center,axis=0)
    u = np.cross(d,[0,0,1])
    u /= np.linalg.norm(u,axis=1)[:,None]
    w = np.cross(d,u)
    w /= np.linalg.norm(w,axis=1)[:,None]
    a = np.arange(10)*math.pi/5
    result = []
    for i in range(8):
        radial = np.outer(np.cos(a),u[i])+np.outer(np.sin(a),w[i])
        result.extend(center[j]+radius[j]*radial for j in (i,i+1))
    return np.vstack(result)


def _axis(block):
    rings = block.reshape(-1,10,3).mean(1)
    return np.vstack((rings[0],(rings[1:-1:2]+rings[2:-1:2])*.5,rings[-1]))


# First vertex of each exposed root segment chain. A clipped fan has
# fewer than seven chains. Keep split end rings together under the bend.
FANS = (
    ((33.835,-3.29),(6488,6545,6629,6713,6797,6881,6965,7043)),
    ((36.589,-4.),(7906,7990,8068,8148)),
    ((43.011,-2.357),tuple(range(14644,15233,84))),
    ((36.64,-12.35),(15832,15916,16000,16025,16109,16193)),
    ((37.88,-12.31),(16845,16911,16995,17079,17145,17229,17313,17391)),
    ((39.23,-12.31),(17623,17707,17791,17875,17959)),
)


def _roots(p,soil):
    # Keep each exposed arm on the shelf below the tree. Contract first,
    # then bend the tip into the rock instead of stretching it down a cliff.
    def gap(points):
        return np.array([z-soil.ray_cast((x,y,20),(0,0,-1),30)[0].z for x,y,z in points])
    for xy,cuts in FANS:
        for a,b in zip(cuts,cuts[1:]):
            src = p[a:b].copy()
            for scale in np.linspace(1,.25,31):
                arm = src.copy()
                arm[:,:2] = xy+scale*(src[:,:2]-xy)
                clearance = gap(arm)
                if clearance.max()<.86 and clearance[-6:].max()<.31:
                    break
            u = np.linalg.norm(arm[:,:2]-xy,axis=1)
            u /= u.max()
            drop = max(0.,((clearance[-6:]+.035)/np.maximum(u[-6:],.1)).max())
            assert drop<1., (a,drop)
            arm[:,2] -= u*drop
            assert gap(arm[-6:]).max()<-.01
            p[a:b] = arm


# Existing limbs protruding over the road where the source lost its sprays.
LIMBS = (15412,15496,16381,16401,16433,16493,17489)


def _sprays(tips,wood):
    def frame(vector):
        x = vector/np.linalg.norm(vector)
        y = np.cross([0,0,1],x)
        y /= np.linalg.norm(y)
        return np.array([x,y,np.cross(x,y)])
    for j,i in enumerate(LIMBS):
        a,b = wood[i:i+8].reshape(2,4,3).mean(1)
        length = np.linalg.norm(b-a)
        assert 1.3<length<3.
        donor = tips[j]
        root = donor[:2].mean(0)
        delta = donor[2]-root
        local = (donor-root) @ frame(delta).T / np.linalg.norm(delta)
        local *= [length,min(length,1.43),min(length,1.6)]
        yield a + local @ frame(b-a)


def _restore(source,soil):
    old,f = _coords(source),_faces(source)
    p = old.copy()
    donor = f[f.max(1)<160]
    assert len(donor)==288 and len(p)==20928
    # Lower two exposed feet together with their complete root fans.
    for first,start,end in ((5940,6488,7043),(14044,14644,15232)):
        drop = max(0.,_gap(soil,p[first:first+10])+.045)
        assert drop<1.
        p[first:first+10,2] -= drop
        p[start:end,2] -= drop
    extra,faces,axes = [],[],[]
    for values,cuts,shift in PATCHES:
        stem = _profile(old,values)
        # Match the surviving vertices before extending the foot to the bed.
        match = []
        for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
            delta = old[a:b,None,:]-stem[None,j*20:j*20+20,:]
            dist = np.linalg.norm(delta,axis=2)
            assert dist.min(1).max()<.00004
            match.extend(dist.argmin(1)+20*j)
        assert len(set(match))==len(match)
        a,b = cuts[0],cuts[-1]
        stem[match] = old[a:b]
        if a==7406:
            # The upper half of the middle stem is complete.
            stem[80:] = old[b:b+80]
        stem[:10,0] += shift
        drop = max(0.,_gap(soil,stem[:10])+.045)
        assert drop<3.
        stem[:10,2] -= drop
        if a==7043:
            p[7136:7406] += [shift,0,-drop]
        if a==7406:
            p[7906:8148] += [shift,0,-drop]
        p[a:b] = stem[match]
        current = f[(f[:,0]>=a)&(f[:,0]<b)]
        present = {tuple(sorted(t)) for t in np.array(match)[current-a]}
        limit = 80 if a==7406 else 160
        original = [t for t in donor if t.max()<limit]
        missing = np.array([t for t in original if tuple(sorted(t)) not in present])
        assert len(missing)+len(present)==len(original)
        # Every original face is retained exactly once across both meshes.
        used,indices = np.unique(missing,return_inverse=True)
        faces.extend((indices.reshape(-1,3)+len(extra)).tolist())
        extra.extend(stem[used])
        axes.append(_axis(stem))
        assert _gap(soil,stem[:10])<-.01
    _roots(p,soil)
    assert len(faces)==591
    axes += [_axis(p[i:i+160]) for i in NORTHERN]
    axes += [_axis(p[i:i+20*n]) for i,n in SOUTHERN]
    for i in NORTHERN:
        assert _gap(soil,p[i:i+10])<.001
    # The orphaned end caps of the clipped boughs are disconnected from
    # other faces. Re-seat them in the restored right-hand crown.
    loose = (old[:,0]>39.51)&(old[:,1]<-8)
    assert loose.sum()==50 and (loose[f].any(1)==loose[f].all(1)).all()
    # Register the eleven small twig ends on existing branch axes.
    sites = (16381,16389,16401,16409,16433,16441,16453,16461,16469,17457,17489)
    ids = np.flatnonzero(loose & (p[:,2]>4)).reshape(-1,4)
    for branch,group in zip(sites,ids,strict=True):
        start,end = p[branch:branch+8].reshape(2,4,3).mean(1)
        p[group] += (.08*start+.92*end)-p[group].mean(0)
    # The six-sided remnant belongs on a lateral root, below grade.
    p[17617:17623] += p[17701:17707].mean(0)-p[17617:17623].mean(0)
    return p,np.asarray(extra),np.asarray(faces),axes


def _mesh(name,p,t,anchor,materials):
    data = bpy.data.meshes.new(name)
    data.from_pydata(p.tolist(),[],t.tolist())
    for material in materials:
        data.materials.append(material)
    data.update()
    obj = bpy.data.objects.new(name,data)
    obj.color = anchor.color
    for collection in anchor.users_collection:
        collection.objects.link(obj)
    return data


def _crowns(axes):
    # Reuse the boughs in the model. Each spray has a woody rib and
    # twenty triangles of needles. The two base vertices straddle the axis.
    donor = bpy.context.scene.objects[slope.DONOR]
    v = _coords(donor)
    tips = v[24:].reshape(76,63,3)
    local = tips[:,:,:2]-tips[:,:2,:2].mean(1)[:,None,:]
    z = (tips[:,:,2]-v[:,2].min())/np.ptp(v[:,2])
    chunks = []
    for i,axis in enumerate(axes):
        top = axis[-1,2]
        if i>=len(axes)-len(SOUTHERN):
            # Only the bottom of these four crowns is sparse. Keep the
            # original upper layers and the open line of sight up the road.
            top = min(top-.3,10.1)
            length,width = 4.9,1.22
        else:
            length = min(top-3.20,.82*(top-axis[0,2]),10.5)
            width = min(1.64,length*.25)
        angle = i*2.39996 + .76
        s,c = math.sin(angle),math.cos(angle)
        xy = local @ np.array([[c,s],[-s,c]])*(width/2.98)
        branch = np.empty_like(tips)
        branch[:,:,2] = top+(z-1)*length
        xy *= 1.+.55*z[:,0,None,None]**2
        for j in (0,1):
            branch[:,:,j] = xy[:,:,j]+np.interp(branch[:,:,2],axis[:,2],axis[:,j])
        chunks.extend(branch)
    chunks.extend(_sprays(tips,_coords(_object(PATH,'écorce'))))
    points = np.asarray(chunks).reshape(-1,3)
    tri = np.arange(len(points)).reshape(-1,3)
    mesh = _mesh(TIPS,points,tri,_object(PATH,'écorce'),donor.data.materials)
    slots = np.empty(len(donor.data.polygons),np.int32)
    donor.data.polygons.foreach_get('material_index',slots)
    mesh.polygons.foreach_set('material_index',np.r_[np.tile(slots[8:],len(axes)),slots[8:8+21*len(LIMBS)]])
    mesh.update()


def check():
    objects = bpy.context.scene.objects
    count = sum(_schist(f,False) for f in STONE)
    p,extra,t,axes = _restore(objects[OLD+_object(PATH,'écorce').name],_soil())
    assert np.max(np.abs(_coords(_object(PATH,'écorce'))-p))<.00004
    assert np.max(np.abs(_coords(objects[WOOD])-extra))<.00002
    assert np.array_equal(_faces(objects[WOOD]),t)
    for fam,mat,n in ((PATH,'épines',4),(EDGE,'roc',5)):
        obj = _object(fam,mat)
        assert len(objects[OLD+obj.name].data.polygons)-len(obj.data.polygons)==n
        pts = _coords(obj)
        assert not ((pts[:,0]>39.51)&(pts[:,1]<-8)).any()
    all_tips = _coords(objects[TIPS]).reshape(-1,63,3)
    branches = all_tips[:-len(LIMBS)].reshape(len(axes),76,63,3)
    for group,i in zip(all_tips[-len(LIMBS):],LIMBS):
        start,end = p[i:i+8].reshape(2,4,3).mean(1)
        assert np.linalg.norm(group[:2].mean(0)-start)<.00001
        assert np.linalg.norm(group[2]-end)<.00001
    error = 0.
    for q,axis in zip(branches,axes):
        mid = q[:,:2].mean(1)
        centers = np.column_stack([np.interp(mid[:,2],axis[:,2],axis[:,j]) for j in (0,1)])
        error = max(error,np.linalg.norm(centers-mid[:,:2],axis=1).max())
    assert error<.001
    print('East bend: stone faces',count,'restored stem faces',len(t),
          'boughs',len(all_tips),'axis error (m)',round(error,7))


def build(reserve):
    source = _object(PATH,'écorce')
    needles = _object(PATH,'épines')
    changed = {source,needles}
    changed.update(_object(f,m) for f in STONE for m in ('roc','mousse'))
    for obj in changed:
        _save(obj,reserve)
    _detach(needles,4)
    _detach(_object(EDGE,'roc'),5)
    for family in STONE:
        _schist(family,True)
    p,extra,t,axes = _restore(source,_soil())
    _write(source,_coords(source),p)
    _mesh(WOOD,extra,t,source,source.data.materials)
    _crowns(axes)
    bpy.context.view_layer.update()
    check()
    return {obj.name for obj in changed}|{WOOD,TIPS}
