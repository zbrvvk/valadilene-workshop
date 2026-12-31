"""Fit the entrance name board to the mullions and inspect the approach.

The station clock, main door and numbered cameras are fixed. The alternate
072 view is a hypothesis about the foreground path.
"""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_study import street_view
from turn import _coords

SIGN = 'XVII 10 · Gare • lettrage de la verrière'
FRAME = 'Parvis • porches | ironS'
PANE = 'Parvis • porches | paneS'
FACE = 'Parvis • terrasse | roadS'
RAILS = 'Station · name board carriers'
MID = -36.445
DROP = .885
WIDTH = .79
FLAG = 'station_board'
VIEWS = (
    ('Maple and station', (-54.75,-46.15,2.98), (-48.26,-53.765,2.965), 40.25),
    ('Below the station clock', (-40.86,-76.50,3.47), (-36.39,-82.30,4.55), 32.),
)
CROSSING = ('Allée.015','Allée.016','Bordure.030','Bordure.031','Bordure.032','Bordure.033')
CARRIERS = (5.901-DROP,6.314-DROP)
REAR, FRONT = -82.344,-82.296


def write(obj, points):
    inv = np.linalg.inv(np.asarray(obj.matrix_basis))
    q = points @ inv[:3,:3].T + inv[:3,3]
    obj.data.vertices.foreach_set('co', q.astype(np.float32).ravel())
    obj.data.update()


def seat(town):
    sign = town.objects[SIGN]
    pts = _coords(sign)
    assert len(pts)==3252 and sign.parent is None
    assert abs(pts[:,2].min()-5.869)<.002 and abs(pts[:,1].min()+82.463)<.002
    sign.data = sign.data.copy()
    pts[:,0] = MID+(pts[:,0]-MID)*WIDTH
    pts[:,2] -= DROP
    # The ten old fixing pins ended behind the glazing. Bring their rear
    # caps into two steel carriers, spanning both vertical jamb extensions.
    cap = pts[:,1]<-82.40
    assert np.count_nonzero(cap)==100
    pts[cap,1] = -82.321
    write(sign, pts)
    verts, faces = [], []
    for h in CARRIERS:
        j = len(verts)
        for z in (h-.033,h+.033):
            verts.extend((x,y,z) for x,y in (
                (MID-1.24,REAR),(MID+1.24,REAR),(MID+1.24,FRONT),(MID-1.24,FRONT)))
        for face in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            faces.append(tuple(j+i for i in face))
    mesh = bpy.data.meshes.new(RAILS)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(sign.data.materials[0])
    mesh.update()
    obj = bpy.data.objects.new(RAILS,mesh)
    for s in sign.users_scene:
        s.collection.objects.link(obj)
    obj.color = sign.color


def age(obj,index,tint,roughness,metal=None,area="Station"):
    if obj.data.users>1:
        obj.data = obj.data.copy()
    material = obj.data.materials[index].copy()
    material.name = area+" / "+obj.name.split(' | ')[-1]+' / '+str(index)
    tree = material.node_tree
    bsdf, = (n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    base = bsdf.inputs['Base Color']
    if base.is_linked:
        node = tree.nodes.new('ShaderNodeMixRGB')
        node.name = 'Weathering'
        node.location = bsdf.location+Vector((-250,330))
        node.blend_type = 'MULTIPLY'
        node.inputs[0].default_value = 1.
        node.inputs[2].default_value = (*tint,1.)
        tree.links.new(base.links[0].from_socket,node.inputs[1])
        tree.links.new(node.outputs[0],base)
    else:
        base.default_value = (*tint,1.)
    rough = bsdf.inputs['Roughness']
    for edge in list(rough.links):
        tree.links.remove(edge)
    rough.default_value = roughness
    if metal is not None:
        bsdf.inputs['Metallic'].default_value = metal
    obj.data.materials[index] = material
    return bsdf


def brick(town):
    # Only the hall shell and platform masonry use this bond. Keep the
    # mechanical pieces and both faces of the door in their own materials.
    from orchard import finish
    shell = town.objects['Parvis • halle | brickS']
    side = town.objects['Parvis • piliers | brickS']
    assert side.data.materials[0]==shell.data.materials[0]
    mat = shell.data.materials[0].copy()
    mat.name = 'Station / platform brick'
    finish(mat,'brick')
    colours = mat.node_tree.nodes['Moss and oxide'].color_ramp
    colours.elements[0].color = (.66,.70,.68,1.)
    colours.elements[1].color = (1.27,1.24,1.17,1.)
    for o in (shell,side):
        if o.data.users>1:
            o.data = o.data.copy()
        o.data.materials[0] = mat


def light(town):
    entry = town.objects['74 · Свет у входа']
    entry.data = entry.data.copy()
    entry.data.energy = 57.
    entry.data.color = (.88,.92,1.)
    data = bpy.data.lights.new('Station / clerestory', 'SPOT')
    data.energy = 5350.
    data.color = (.93,.93,1.)
    data.spot_size = 1.35
    data.spot_blend = .48
    data.shadow_soft_size = .17
    data.volume_factor = .015
    spot = bpy.data.objects.new('Station · light through the trusses', data)
    for s in entry.users_scene:
        s.collection.objects.link(spot)
    spot.location = (-28.30,-85.60,7.75)
    spot.rotation_euler = (Vector((-18.9,-92.45,4.73))-spot.location).to_track_quat('-Z','Y').to_euler()


def outside(camera, obj, scene):
    """Clip each face in camera space to the forward 4:3 viewing pyramid."""
    a,b,c,d = camera.data.view_frame(scene=scene)
    assert a.z<0 and abs((a.x-c.x)/(a.y-c.y)-4/3)<.0001
    right, top = a.x/-a.z, a.y/-a.z
    left, bottom = c.x/-c.z, c.y/-c.z
    inv = camera.matrix_basis.inverted() @ obj.matrix_basis
    planes = [Vector(n) for n in ((1,0,right),(-1,0,-left),(0,1,top),(0,-1,-bottom))]
    for f in obj.data.polygons:
        poly = [inv @ obj.data.vertices[i].co for i in f.vertices]
        for plane in planes:
            if not poly:
                break
            clipped = []
            for p,q in zip(poly,poly[1:]+poly[:1]):
                a,b = plane.dot(p),plane.dot(q)
                if a<=0:
                    clipped.append(p)
                if (a<0<b) or (b<0<a):
                    clipped.append(p.lerp(q,a/(a-b)))
            poly = clipped
        if poly:
            return False
    return True


def verify(town):
    assert town[FLAG]=='CX'
    sign = town.objects[SIGN]
    pts = _coords(sign)
    rail = town.objects[RAILS]
    glass = _coords(town.objects[PANE])
    assert set(rail.users_scene)==set(sign.users_scene)
    assert glass[:,1].max()<REAR-.1
    caps = pts[pts[:,1]<-82.25]
    assert len(caps)==100
    bars = _coords(rail).reshape(2,8,3)
    posts = _coords(town.objects[FRAME])
    for bar,h in zip(bars,CARRIERS):
        low,high = bar.min(0),bar.max(0)
        pins = caps[abs(caps[:,2]-h)<.03]
        assert len(pins)==50 and np.all(pins>low) and np.all(pins<high)
        # 5 fixing pins, each with a ten-sided rear cap.
        for center in MID+WIDTH*np.array([-1.52,-.72,0.,.72,1.52]):
            assert np.count_nonzero(abs(pins[:,0]-center)<.03)==10
        for center in (MID-.774,MID+.774):
            mask = (abs(posts[:,0]-center)<.042)&(abs(posts[:,1]+82.402)<.069)
            post = posts[mask]
            assert len(post)==8 and post[:,2].min()<low[2]<high[2]<post[:,2].max()
            assert low[1]<post[:,1].max()<high[1]
            assert low[0]<post[:,0].min()<post[:,0].max()<high[0]
    street, = (s for s in bpy.data.scenes if s.name.startswith('08 '))
    trial = street.objects['Street · '+VIEWS[0][0]]
    original, = (o for o in town.objects if o.type=='CAMERA' and o.name.startswith('072 ·'))
    for key in CROSSING:
        assert not outside(original,town.objects[key],town),key
        assert outside(trial,town.objects[key],street),key
    print('Station sign: ten rear caps on two carriers, four upright contacts')
    print('Station park: both paths and four kerbs outside the additional view')


def build(town):
    assert town.get('rear_garden_finish')=='CIX' and FLAG not in town
    seat(town)
    age(town.objects[SIGN],1,(.136,.111,.069),.56,.51)
    age(town.objects[SIGN],2,(.079,.066,.048),.57,.53)
    age(town.objects[FACE],0,(.245,.232,.238),.49)
    pane = age(town.objects[PANE],0,(.68,.688,.72),.39)
    pane.inputs['Alpha'].default_value = .46
    pane.inputs['Transmission Weight'].default_value = .18
    lamp = age(town.objects['Parvis • porches | lampS'],0,(.81,.87,1.),.55)
    lamp.inputs['Emission Strength'].default_value = .82
    lamp.inputs['Emission Color'].default_value = (.65,.74,.87,1.)
    brick(town)
    light(town)
    for view in VIEWS:
        street_view(view)
    town[FLAG] = 'CX'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CX')
