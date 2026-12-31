"""Wider verge stones on the climb. Dimensions are a fit to view 179."""
import bpy
import numpy as np
from mathutils import Vector

from turn import _coords
from slope import _write
import climb_edge
import lamps
import hill_iron

CURB = lamps.KERB
ROAD = 'Beffroi • lacets | Paves'
OLD = 'CIV · '
ADDED = (.215, .25)


def broaden(p):
    """Widen outwards and mitre neighbouring blocks without moving the flares."""
    q = p.copy()
    blocks = q[8:].reshape(87, 2, 8, 3)
    for side, amount in enumerate(ADDED):
        for index in ((0,3,4,7) if side == 0 else (1,2,5,6)):
            row = blocks[:,side,index]
            x = row[:,0]
            t = np.clip(np.minimum((x-52)/7, (75-x)/8), 0, 1)
            if index < 4:
                row[:,2] -= .14*t*t*(3-2*t)
            row[:,1] += (1-2*side)*amount*t*t*(3-2*t)
    # Adjacent ends used different offsets, leaving a sawtooth in the bend.
    # Meet on the original mean line. Retain the narrow longitudinal joint.
    rows = blocks[::-1]
    for a,b in ((3,0),(2,1),(7,4),(6,5)):
        hi = rows[:-1,:,a]
        lo = rows[1:,:,b]
        assert np.max(abs(hi[:,:,0]-lo[:,:,0])) < .0021
        hi[:,:,1] = lo[:,:,1] = .5*(hi[:,:,1]+lo[:,:,1])
    return q


def backup(obj):
    reserve = bpy.data.collections['Reserve · Earlier street']
    assert reserve.hide_render and reserve.hide_viewport
    old = obj.copy()
    old.name = OLD+obj.name
    reserve.objects.link(old)


def build():
    town = bpy.context.scene
    stone = town.objects[CURB]
    lamps.check()
    backup(stone)
    p = _coords(stone)
    _write(stone,p,broaden(p))
    bpy.context.view_layer.update()


SEATS = (lamps.TARGETS[0], (-25.90, 48.936, 51.55))
ANGLE = (51.25, -6.20, 1.12, 1.6448, 0., -1.7207, 64.8)


def change_material(obj, suffix, factor):
    if obj.data.users > 1:
        obj.data = obj.data.copy()
    mat = obj.data.materials[0].copy()
    mat.name = 'Climb · '+suffix
    obj.data.materials[0] = mat
    nodes = mat.node_tree.nodes
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    socket = bsdf.inputs['Base Color']
    old = socket.links[0].from_socket
    tint = nodes.new('ShaderNodeMixRGB')
    tint.name = 'Weathered surface'
    tint.location = bsdf.location + Vector((-230,320))
    tint.blend_type = 'MULTIPLY'
    tint.inputs[0].default_value = 1.
    tint.inputs[2].default_value = (*factor,1.)
    mat.node_tree.links.new(old,tint.inputs[1])
    mat.node_tree.links.new(tint.outputs[0],socket)


def glass(objects):
    # The same unlit grey panes appear at the gate in 060.
    backup(objects['Réverbères doubles | VerreD'])
    keys = [lamps.RIGHT[-1], lamps.LEFT+'946_0', lamps.LEFT+'946_1', 'Réverbères doubles | VerreD']
    mat = objects[keys[0]].data.materials[0].copy()
    mat.name = 'Climb · storm glass'
    shader = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs['Emission Strength'].default_value = .085
    shader.inputs['Emission Color'].default_value = (.74,.68,.48,1.)
    for name in keys:
        o = objects[name]
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.materials[0] = mat


CORNER = ('Hotel corner', (-6.25,-2.4,3.02), (15.910104,-13.970715,2.800095), 39.25)


VIEWS = (CORNER,
         ('Back to the street bridge', (51.5,-7.74,1.81), (23.7,-8.19,1.15), 40.),
         ('Church gate from the crest', (69.72,-9.62,4.69), (87.24,-11.3,1.2), 39.))


def street_view(view):
    """Add a model inspection view to scene 08."""
    street = next(s for s in bpy.data.scenes if s.name.startswith('08 '))
    label, eye, target, lens = view
    cam = street.objects['Street · Approach to the bridge'].copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = 'Street · '+label
    street.collection.objects.link(cam)
    cam.location = eye
    cam.rotation_euler = (Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens = lens


def new_view():
    # The numbered camera remains in the town and is still available here.
    sky = next(s for s in bpy.data.scenes if s.name.startswith('04 '))
    cam = sky.camera.copy()
    cam.data = cam.data.copy()
    cam.name = cam.data.name = '179 study · Church climb'
    sky.collection.objects.link(cam)
    cam.location = ANGLE[:3]
    cam.rotation_euler = ANGLE[3:6]
    cam.data.lens = ANGLE[6]
    sky.camera = cam



def trim(objects, edit):
    """Keep each loose grass triangle whole and re-seat it beyond the kerb."""
    soil = objects[climb_edge.SOIL]
    p, t, banks, blades = climb_edge._parts(soil)
    q = p.copy()
    blocks = _coords(objects[CURB])[8:].reshape(87,2,8,3)[::-1]
    xyz = p[blades]
    x,y = xyz[:,:,:2].transpose(2,0,1)
    mid = blocks[:,:2,4].mean(axis=1)
    side = y.mean(1) > np.interp(x.mean(1),mid[:,0],mid[:,1])
    moved = np.zeros(len(blades),bool)
    for j in range(2):
        sign = 1-2*j
        # Sample both ends of every individual stone, including its taper.
        line = blocks[:,j,[4+j,7-j]].reshape(-1,3)
        assert np.min(np.diff(line[:,0]))>0
        gap = (sign*(y-np.interp(x,line[:,0],line[:,1]))).min(1)
        affected = (side==(j==0)) & (gap<.015) & (x.mean(1)>52) & (x.mean(1)<75)
        if not edit:
            assert not affected.any()
            continue
        # Stagger the new roots over the verge. Preserve the blade shape.
        dy = .045-gap[affected]+.15*np.sin(x[affected,0]*127.)**2
        q[blades[affected],1] += sign*dy[:,None]
        moved |= affected
    if edit:
        backup(soil)
        grade = climb_edge._surface(q,t,banks)
        dz = climb_edge._seat(q,blades[moved],grade)
        q[blades[moved],2] -= dz[:,None]+.012
        assert not np.any((p!=q).any(1)[t[np.isin(t[:,0],blades.ravel(),invert=True)]])
        _write(soil,p,q)
        print('Climb: grass triangles moved to the verge',moved.sum())
    else:
        before = _coords(objects[OLD+climb_edge.SOIL])
        delta = (q-before)[blades]
        assert np.ptp(delta,axis=1).max()<.00002
        assert (abs(delta)>1.e-4).any()
        print('Climb: checked grass clearance on',len(blades),'triangles')


def strata(obj):
    """Break up the moss on steep exposed faces with tilted seams of slate."""
    mat = obj.data.materials[0].copy()
    mat.name = 'Climb · lichen on slate'
    obj.data.materials[0] = mat
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bsdf = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    def node(kind,x,y):
        n = nodes.new('ShaderNode'+kind)
        n.location = (x,y)
        return n
    pos = node('NewGeometry',-1480,-860)
    wave = node('TexWave',-990,-900)
    wave.bands_direction = 'Z'
    for name,value in [('Scale',.57),('Distortion',6.2),('Detail',5.5),
                       ('Detail Scale',1.42),('Detail Roughness',.74)]:
        wave.inputs[name].default_value = value
    rot = node('VectorRotate',-1230,-860)
    rot.inputs['Axis'].default_value = (1.,.35,0.)
    rot.inputs['Angle'].default_value = -.27
    link(pos.outputs['Position'],rot.inputs['Vector'])
    link(rot.outputs[0],wave.inputs['Vector'])
    ramp = node('ValToRGB',-730,-900)
    a,b = ramp.color_ramp.elements
    a.position,a.color = .018,(.22,.25,.28,1)
    b.position,b.color = .36,(.86,.87,.89,1)
    ramp.color_ramp.elements.new(.86).color = (1.,1.,1.,1.)
    link(wave.outputs[0],ramp.inputs[0])
    mix = node('MixRGB',-390,-780)
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = .83
    link(bsdf.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
    link(ramp.outputs[0],mix.inputs[2])
    link(mix.outputs[0],bsdf.inputs['Base Color'])
    relief = node('Bump',-370,-1010)
    relief.inputs['Strength'].default_value = .45
    relief.inputs['Distance'].default_value = .029
    link(bsdf.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    link(ramp.outputs[0],relief.inputs['Height'])
    link(relief.outputs[0],bsdf.inputs['Normal'])


def wet_edges(obj):
    """Worn, damp borders follow the curved road across the entire bend."""
    a = obj.data.attributes.new('wet verge','FLOAT','POINT')
    a.data.foreach_set('value',np.tile(np.array([1.,1.,0.,1.,1.],np.float32),176))
    mat = obj.data.materials[0]
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bsdf = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    attr = nodes.new('ShaderNodeAttribute')
    attr.attribute_name = a.name
    attr.location = (-1210,820)
    patch = nodes.new('ShaderNodeTexNoise')
    patch.location = (-1200,570)
    patch.inputs['Scale'].default_value = 6.8
    patch.inputs['Detail'].default_value = 5.
    link(next(n for n in nodes if n.type=='NEW_GEOMETRY').outputs['Position'],patch.inputs[0])
    mix = nodes.new('ShaderNodeMath')
    mix.operation = 'MULTIPLY_ADD'
    mix.location = (-930,820)
    link(patch.outputs['Fac'],mix.inputs[0])
    mix.inputs[1].default_value = .55
    link(attr.outputs['Fac'],mix.inputs[2])
    edge = nodes.new('ShaderNodeMapRange')
    edge.location = (-710,820)
    link(mix.outputs[0],edge.inputs[0])
    edge.inputs[1].default_value = 1.05
    edge.inputs[2].default_value = 1.29
    tint = nodes.new('ShaderNodeMixRGB')
    tint.location = (-480,820)
    tint.blend_type = 'MULTIPLY'
    link(edge.outputs[0],tint.inputs[0])
    link(bsdf.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
    tint.inputs[2].default_value = (.32,.30,.22,1.)
    link(tint.outputs[0],bsdf.inputs['Base Color'])
    sheen = nodes.new('ShaderNodeMath')
    sheen.operation = 'MULTIPLY_ADD'
    sheen.location = (-480,610)
    link(edge.outputs[0],sheen.inputs[0])
    sheen.inputs[1].default_value = -.21
    sheen.inputs[2].default_value = .56
    link(sheen.outputs[0],bsdf.inputs['Roughness'])


def apply():
    town = bpy.context.scene
    objects = town.objects
    assert town.get('bank_cover') and 'climb_study' not in town
    build()
    town['climb_study'] = 'CV · Verge stones'
    for key in [*lamps.RIGHT, *(lamps.LEFT+str(n)+'_'+str(i)
                              for n in (944,945,946) for i in (0,1)), ROAD]:
        backup(objects[key])
    trim(objects, True)
    lamps.build()
    hill_iron.build(objects)
    glass(objects)
    strata(objects[climb_edge.SOIL])
    change_material(objects[CURB], 'kerbstone', (.53,.54,.49))
    change_material(objects[ROAD], 'grit', (.66,.65,.57))
    wet_edges(objects[ROAD])
    new_view()
    for view in VIEWS:
        street_view(view)
    bpy.context.view_layer.update()
    import ridge
    ridge.check()


def _widths(p, cam, sky):
    from mill_rays import project
    blocks = p[8:].reshape(87,2,8,3)[::-1]
    out = []
    for side in range(2):
        xy = []
        for k in (4,5):
            line = [project(cam,sky,point) for point in blocks[18:64,side,k][::-1]]
            x,y = np.array(line).T
            i = np.flatnonzero(y<336)[-1]
            assert np.all(np.diff(y[i:])>0) and y[-1] > 450
            xy.append(np.interp([350,375,400,425,450],y[i:],x[i:]))
        out.extend(xy[1]-xy[0])
    return np.asarray(out)


def bearings(objects, q):
    """Test the lower bed and both lips of the actual adjoining solids."""
    from approach import _sample_meshes
    paving = _sample_meshes([objects[ROAD]])
    pts,tri,banks,_ = climb_edge._parts(objects[climb_edge.SOIL])
    soil = climb_edge._surface(pts,tri,banks)
    blocks = q[8:].reshape(87,2,8,3)[::-1]
    inner,outer = [],[]
    for j in range(2):
        for k in range(87):
            p = blocks[k,j]
            for t in (.04,.25,.5,.75,.96):
                for b,tree,record in ((1-j,paving,inner),(j,soil,outer)):
                    x,y,z = (1-t)*p[b]+t*p[3-b]
                    if tree is soil and not 54 < x < 73:
                        continue
                    point = tree.ray_cast((x,y,z+.35),(0,0,-1),.7)[0]
                    if point is None:
                        raise ValueError((x,y,z,j,k))
                    record.append(point.z-z)
    for name, samples in [('inside',inner),('verge',outer)]:
        print(name, len(samples), 'bearing depths (mm)',np.round(1000*np.percentile(samples,[0,50,100]),2))
        assert min(samples)>.001


def check():
    objects = bpy.context.scene.objects
    sky = next(s for s in bpy.data.scenes if s.name.startswith('04 '))
    cam = objects['179 · Подъём к церкви']
    assert sky.objects.get(cam.name) == cam and sky.camera != cam
    assert abs(cam.data.lens-51.132)<.001
    assert np.max(abs(np.r_[list(sky.camera.location),list(sky.camera.rotation_euler),
                            sky.camera.data.lens]-ANGLE))<.0001
    p = _coords(objects[OLD+CURB])
    q = _coords(objects[CURB])
    assert np.max(abs(q-broaden(p)))<.00003
    for points in [p,q]:
        rows = points[8:].reshape(87,2,8,3)[::-1]
        gap = abs(rows[1:,:,4:6,1]-rows[:-1,:,[7,6],1])
        print('Kerb joints:',gap.size,'edge offsets, largest (mm)',round(1000*gap.max(),3))
    assert gap.max()<.00001
    assert np.array_equal(_coords(objects[ROAD]), _coords(objects[OLD+ROAD]))
    trim(objects, False)
    bearings(objects,q)
    hill_iron.check(objects)
    # Approximate screen-space spans, read on 800 x 600 rows 350..450.
    target = [47,49,55,60,66, 61,62,68,72,73]
    for name, pts in [('CIV',p),('CV',q)]:
        widths = _widths(pts,cam,sky)
        print(name, '179 kerb widths (px)',widths.round(1),
              'mean absolute error',round(np.mean(abs(widths-target)),2))
    assert np.all(abs(widths-target)<abs(_widths(p,cam,sky)-target))
    for key in [lamps.RIGHT[-1],lamps.LEFT+'946_0',lamps.LEFT+'946_1', 'Réverbères doubles | VerreD']:
        assert objects[key].data.materials[0].name == 'Climb · storm glass'
