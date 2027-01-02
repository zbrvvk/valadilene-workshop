"""CXXIV. Recover the fan of road between the hotel and the canal.

Leave the long straight, original cameras, bridge and opposing frontage in
place. The new approach follows a proposed pair of kerbs inferred from 173.
The two camera studies are alternate fits, not recovered camera settings.
"""
from pathlib import Path
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from turn import _coords, _faces
from bridge import _islands
from station_name import write
import junction

FLAG = 'street_scale'
BLOCK = 'Pont • chaussée | pavéPont'
RETURN = 'Pont • retour de pierre | rivePont'
FLAGS = 'Pont • mobilier des rives | pavéPont'
STONE = 'Pont • mobilier des rives | bordPont'
DECK = 'Pont • canal | voiePont'
BEND = 'Pont • trottoir courbe | bordPont'
BED = 'Pont • rive nord | roc'
LIVE = 'Road · remaining bank paving'
ROAD = 'Road · hotel to bridge'
WALK = 'Road · south walk'
FOG = ('LXXIX · Brume de la vallée','LXXIX · Brume sur les toits')
# label, position, camera right/down/forward in world axes (columns),
# pixel focal length, principal point and near plane at 800 x 600.
CAMERAS = (
    ('Across from the bakery',(-29.590648,-37.18356,4.582331),
     ((.9998855,-.01440083,-.00464268),(.00458554,-.00399826,.9999815),
      (-.01441912,-.99988829,-.00393177)),1439.596,409.66,317.792,21.50),
    ('Road to the canal',(-5.083,-2.432,2.605),
     [[-0.476939452, -0.017014931, 0.878771444], [-0.878926989, 0.013798011, -0.476756712], [-0.004013316, -0.999760025, -0.021535698]],837.818,400.,320.921,.025),
)


def add_cameras(poses):
    street = next(s for s in bpy.data.scenes if s.name.startswith('08 '))
    for label,eye,axes,f,u,v,near in poses:
        key = 'Street · '+label
        assert key not in street.objects
        data = bpy.data.cameras.new(key)
        data.sensor_width = 36
        data.sensor_fit = 'HORIZONTAL'
        data.lens = f*36/800
        data.shift_x,data.shift_y = (400-u)/800,(v-300)/800
        data.clip_start,data.clip_end = near,440
        obj = bpy.data.objects.new(key,data)
        street.collection.objects.link(obj)
        m = Matrix((np.array(axes)@np.diag([1,-1,-1])).tolist()).to_4x4()
        m.translation = eye
        obj.matrix_world = m


def check_cameras(poses):
    street = next(s for s in bpy.data.scenes if s.name.startswith('08 '))
    found = set()
    for label,eye,axes,f,u,v,near in poses:
        c = street.objects['Street · '+label]
        m = np.array(c.matrix_basis)
        assert np.allclose(m[:3,3],eye,atol=.0001)
        assert np.allclose(m[:3,:3],np.array(axes)@np.diag([1,-1,-1]),atol=.00001)
        assert abs(c.data.lens-f*36/800)<.0001
        assert abs(c.data.shift_x-(400-u)/800)<1e-6
        assert abs(c.data.shift_y-(v-300)/800)<1e-6
        assert abs(c.data.clip_start-near)<.0001
        found.add(c)
    return found


def smooth(t):
    t = np.clip(t,0.,1.)
    return t*t*(3.-2.*t)


def south(x):
    return -12.98+2.03*smooth((x+1.)/10.18)


def north(x):
    if x < -4.:
        return junction.limits(x)[1]
    if x < 1.17832:
        return -5.37+.9705*smooth((x+4.)/5.17832)
    return -4.3995-1.518*smooth((x-1.17832)/8.41668)


def duplicate(obj):
    assert not obj.parent and not obj.modifiers
    obj.data = obj.data.copy()


def retire(obj):
    shared = bpy.data.collections['Map · Shared town surfaces']
    if obj.name in shared.objects:
        shared.objects.unlink(obj)
    obj.hide_render = obj.hide_viewport = True


def remove_groups(obj,predicate):
    p = _coords(obj)
    drop = [i for g in _islands(obj.data) if predicate(p[g]) for i in g]
    assert drop and len(drop)<len(p)
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[i] for i in drop],context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def clear(town):
    # Keep the complete CII stone mesh for its winding and topology tests.
    src = town.objects[BLOCK]
    other = src.copy()
    other.name = LIVE
    duplicate(other)
    for group in src.users_collection:
        group.objects.link(other)
    remove_groups(other,lambda p:p[:,0].mean()<9.485)
    retire(src)
    retire(town.objects[RETURN])
    retire(town.objects[FLAGS])
    # The low courses used to run straight through the higher curved walk.
    stone = town.objects[STONE]
    duplicate(stone)
    remove_groups(stone,lambda p:len(p)>3)
    # Slide the apron into the existing curved edge at x = 1.17832.
    for name in (junction.RIM,junction.PAVEMENT):
        obj = town.objects[name]
        duplicate(obj)
        p = _coords(obj)
        for v in p:
            x,y,z = v
            if x <= -4 or y>=-3.62:
                continue
            old = junction.limits(x)[1]
            d = north(x)-old
            v[1] += d*min(1.,(-3.62-y)/(-3.62-old-.115))
        write(obj,p)


def road_material(source):
    mat = source.copy()
    mat.name = 'Grand-Rue · damp aggregate'
    nodes,links = mat.node_tree.nodes,mat.node_tree.links
    bsdf, = [n for n in nodes if n.type=='BSDF_PRINCIPLED']
    def node(kind,x,y):
        n = nodes.new('ShaderNode'+kind)
        n.location = bsdf.location.x+x,bsdf.location.y+y
        return n
    coord = node('TexCoord',-1040,-470)
    def grain(scale,x,y):
        n = node('TexNoise',x,y)
        links.new(coord.outputs['Object'],n.inputs['Vector'])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 5
        n.inputs['Roughness'].default_value = .74
        return n.outputs['Fac']
    a,b = grain(1.16,-800,-370),grain(24,-800,-760)
    mix = node('MixRGB',-560,-425)
    mix.inputs[0].default_value = .47
    links.new(a,mix.inputs[1])
    links.new(b,mix.inputs[2])
    ramp = node('ValToRGB',-350,-460)
    lo,hi = ramp.color_ramp.elements
    lo.position,hi.position = .352,.648
    lo.color,hi.color = (.008,.006,.005,1),(.091,.076,.059,1)
    links.new(mix.outputs[0],ramp.inputs[0])
    margin = node('Attribute',-780,-1120)
    margin.attribute_name = 'Roadside'
    tint = node('MixRGB',-160,-1440)
    tint.blend_type = 'MULTIPLY'
    tint.inputs[2].default_value = (.30,.26,.22,1)
    links.new(margin.outputs['Fac'],tint.inputs[0])
    links.new(ramp.outputs[0],tint.inputs[1])
    links.new(tint.outputs[0],bsdf.inputs['Base Color'])
    bump = node('Bump',-300,-800)
    bump.inputs['Distance'].default_value = .024
    bump.inputs['Strength'].default_value = .62
    links.new(b,bump.inputs['Height'])
    links.new(bump.outputs[0],bsdf.inputs['Normal'])
    links.new(a,bsdf.inputs['Roughness'])
    return mat


def surface(town):
    vertices,faces,slots = [],[],[]
    def slab(xy,z,h,slot=0):
        first = len(vertices)
        for level in (z,h):
            vertices.extend((x,y,level(x,y)) for x,y in xy)
        faces.extend([(first+3,first+2,first+1,first),tuple(range(first+4,first+8))])
        for k in range(4):
            a,b = first+k,first+(k+1)%4
            faces.append((a,b,b+4,a+4))
        slots.extend([slot]*6)

    def flush(name,materials):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(vertices,[],faces)
        for m in materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',np.array(slots,np.int32))
        mesh.update()
        if name==ROAD:
            value = mesh.attributes.new('Roadside','FLOAT','POINT')
            fades = [1.-min(1.,max(0.,min(y-south(x),north(x)-y)/1.1)) for x,y,z in vertices]
            value.data.foreach_set('value',np.array(fades,np.float32))
        obj = bpy.data.objects.new(name,mesh)
        for coll in town.objects[DECK].users_collection:
            coll.objects.link(obj)
        vertices.clear()
        faces.clear()
        slots.clear()

    def low(x,y):
        return -.07

    def height(x,y):
        # Meet the existing paving and bridge, with a shallow camber.
        t = (y-south(x))/(north(x)-south(x))
        crest = .028+.018*max(0.,4*t*(1-t))
        a = smooth((x+7.73)/7.2)
        b = smooth((9.79-x)/1.35)
        return ((1-a)*(junction.grade(x,y)-.006)+a*crest)*b+.001*(1-b)

    xs = np.linspace(-7.73,9.79,145)
    for a,b in zip(xs,xs[1:]):
        for j in range(12):
            def xy(x,i):
                lo,hi = south(x)-.04,north(x)+.035
                return x,lo+(hi-lo)*i/12
            slab([xy(a,j),xy(b,j),xy(b,j+1),xy(a,j+1)], low,height)
    flush(ROAD,[road_material(town.objects[DECK].data.materials[0])])

    def shoulder(x,y):
        return max(.008,.112-.049*(south(x)-y-.17))
    def curb(x,y):
        return .025+.134*smooth((x+7.73)/3.73)
    def toe(x,y):
        return min(shoulder(x,y),curb(x,y)-.017)
    # Continuous stone bedding below the joints, just below the flag tops.
    def bed(x,y):
        return .005
    for a,b in zip(np.linspace(-7.73,9.55,129)[:-1],np.linspace(-7.73,9.55,129)[1:]):
        slab([(a,min(-13.205,south(a)-1.38)),(b,min(-13.205,south(b)-1.38)),
              (b,south(b)+.002),(a,south(a)+.002)],low,bed)
    for n in range(64):
        a,b = -7.73+n*.270+.003,-7.73+(n+1)*.270-.003
        slab([(a,south(a)-.17),(b,south(b)-.17),(b,south(b)),(a,south(a))],low,curb,1)
    for n in range(32):
        a,b = -7.73+n*.54+.004,-7.73+(n+1)*.54-.004
        def edge(x,t):
            return (1-t)*min(-13.205,south(x)-1.38)+t*(south(x)-.17)
        for j in range(3):
            slab([(a,edge(a,j/3)+.004),(b,edge(b,j/3)+.004),
                  (b,edge(b,(j+1)/3)-.004),(a,edge(a,(j+1)/3)-.004)],low,toe)
    flush(WALK,[town.objects[BLOCK].data.materials[0],town.objects[STONE].data.materials[0]])


def verge(town):
    # Keep the two pieces of the old roadside base on the pavement,
    # clear of the carriageway. The curved walk is 239 mm above datum.
    for slot,count in (('schistePont',256),('ferrurePont',64)):
        obj = town.objects['Pont • mobilier des rives | '+slot]
        p = _coords(obj)
        mask = (abs(p[:,0]-1.591)<.28)&(abs(p[:,1]+4.7365)<.28)&(p[:,2]>.11)
        assert mask.sum()==count
        p[mask] += (3.01,.109,.123)
        duplicate(obj)
        write(obj,p)
    # Transfer the verge by the same offset as its kerb, including
    # the old gutter leaves. Leave the trees and bench on their bases.
    for obj in list(town.objects):
        if not obj.name.startswith(('Pont • mobilier des rives | ','Pont • terre humide | ')):
            continue
        if obj.name in (FLAGS,junction.RIM,junction.PAVEMENT):
            continue
        p = _coords(obj)
        x,y,z = p.T
        a = (x> -4.56)&(x<9.18)&(y<-9.93)&(y> -11.86)&(z<.36)
        b = (x> -3.32)&(x<8.6)&(y> -6.45)&(y< -5.32)&(z<.09)
        if not (a.any() or b.any()):
            continue
        # Move whole meshes of each leaf or sprig across the cutoff.
        which = a|b
        for group in _islands(obj.data):
            if not which[group].any():
                continue
            xx,yy,zz = p[group].mean(axis=0)
            if yy<-8:
                dy = south(xx)+10.95
            else:
                dy = north(xx)+5.71
            p[group] += (0.,dy,.026)
        duplicate(obj)
        write(obj,p)


def haze(town):
    # Thin only the foreground volume between the observer and the street.
    for k in FOG:
        obj = town.objects[k]
        duplicate(obj)
        mat = obj.data.materials[0].copy()
        obj.data.materials[0] = mat
        nodes = mat.node_tree.nodes
        volume, = [n for n in nodes if n.type=='PRINCIPLED_VOLUME']
        density = volume.inputs['Density']
        mix = nodes.new('ShaderNodeMath')
        mix.operation = 'MULTIPLY'
        mix.inputs[1].default_value = .14
        mix.location = volume.location.x-220,volume.location.y
        if density.is_linked:
            mat.node_tree.links.new(density.links[0].from_socket,mix.inputs[0])
        else:
            mix.inputs[0].default_value = density.default_value
        mat.node_tree.links.new(mix.outputs[0],density)


def check_lane(town, edge=north):
    # Sample the complete visible mesh set across the approach. Stop
    # before the bridge lamps and stone sockets start to frame the deck.
    vertices,faces,owners = [],[],[]
    left,right = (-7.75,-13.31,-.2),(9.15,-3.5,2.1)
    if town.get('hotel_bend'):
        right = (9.15,-2.82,2.1)
    for obj in town.objects:
        if (obj.type!='MESH' or not obj.visible_get() or obj.hide_render
                or not obj.visible_camera or not len(obj.data.polygons)
                or 'Brume' in obj.name):
            continue
        p = _coords(obj)
        if (p.min(0)>right).any() or (p.max(0)<left).any():
            continue
        f = _faces(obj)
        tri = p[f]
        f = f[((tri.min(1)<right)&(tri.max(1)>left)).all(1)]
        if len(f):
            ids,index = np.unique(f.ravel(),return_inverse=True)
            faces.extend((index.reshape(-1,3)+len(vertices)).tolist())
            vertices.extend(p[ids].tolist())
            owners.extend([obj.name]*len(f))
    tree = BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    samples = 0
    for x in np.linspace(-7.70,9.14,222):
        for y in np.linspace(south(x)+.10,edge(x)-.10,153):
            hit,_,index,_ = tree.ray_cast((x,y,2),(0,0,-1),2.3)
            assert hit is not None,(x,y)
            assert -.04<hit.z<.10,(x,y,hit.z,owners[index])
            samples += 1
    if town.get('hotel_bend'):
        import hotel_bend
        hotel_bend.footway(tree,owners)
    print('Road surface samples, including planting and street furniture:',samples)


def verify(town):
    assert town[FLAG]=='CXXIV'
    cameras = check_cameras(CAMERAS)
    for name in (BLOCK,RETURN,FLAGS):
        assert town.objects[name].hide_render and not town.objects[name].visible_get()
    frames = {k:town.objects[k] for k in (ROAD,WALK,LIVE,BEND,junction.RIM)}
    for obj in frames.values():
        assert obj.visible_get() and not obj.hide_render
    def heightmap(obj):
        return BVHTree.FromPolygons(_coords(obj),_faces(obj),all_triangles=True)
    edge = north
    if town.get('hotel_bend'):
        from hotel_bend import north as edge
    asphalt = heightmap(frames[ROAD])
    count = 0
    for x in np.linspace(-7.70,9.46,173):
        lo,hi = south(x),edge(x)
        for y in np.linspace(lo+.09,hi-.09,41):
            hit = asphalt.ray_cast((x,y,.5),(0,0,-1),.65)[0]
            assert hit and -.04<hit.z<.055,(x,y,hit)
            count += 1
    print('Grand-Rue: deck samples',count,'widths',
          [round(edge(x)-south(x),3) for x in (-7.73,0.,2.5,6.,9.3)],flush=True)
    check_lane(town,edge)
    return cameras


def build(town):
    assert town.get('shop_return') and not town.get(FLAG)
    clear(town)
    surface(town)
    verge(town)
    haze(town)
    add_cameras(CAMERAS)
    town[FLAG] = 'CXXIV'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXIV')
