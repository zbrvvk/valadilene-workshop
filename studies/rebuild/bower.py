"""Tie both fence panels to the planted gate in 070."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_study import street_view
from turn import _coords, _faces
from station_name import write, age

FLAG = 'garden_grille'
IRON = 'Labyrinthe • prairie | fonteM'
KNOBS = 'Labyrinthe • prairie | rivetM'
POST = 'Labyrinthe • grille | fonteM'
DETAIL = 'Labyrinthe • grille | rivetM'
OLD = -40.4
MID = -40.488
HALF = 1.092
HINGE = -39.614
WALK = 'Мощение · 1038'
NAMES = ['Labyrinthe • fontaine | '+kind for kind in ('marbre','grès')]
VIEWS = (
    ('Hedge opening', (-34.90,-40.44,1.86),(-44.4,-40.36,.78),44.),
    ('Inside the hedge',(-41.61,-40.37,1.58),(-37.13,-40.4,1.39),24.),
)
STEMS = np.linspace(1.29,3.55,12)


def fit(town):
    fence, knobs = [town.objects[k] for k in (IRON,KNOBS)]
    for o in fence,knobs:
        o.data = o.data.copy()
    p = _coords(fence).reshape(2,330,3)
    q = _coords(knobs).reshape(2,12,112,3)
    for group, balls, side in zip(p,q,(-1,1)):
        stems = group[:288].reshape(12,24,3)
        rails = group[288:].reshape(3,14,3)
        centers = stems.mean(1)
        assert np.max(abs(centers[:,:2]-balls.mean(1)[:,:2]))<.0001
        assert np.max(abs(centers[:,0]+37.927))<.0001
        assert np.max(abs(centers[:,1]-(OLD+side*(1.027+.236*np.arange(12)))))<.0001
        target = np.column_stack([np.full(12,HINGE), MID+side*STEMS])
        delta = target-centers[:,:2]
        stems[:,:,:2] += delta[:,None,:]
        balls[:,:,:2] += delta[:,None,:]
        # Move the end rings as a unit. The tubes retain their radii.
        rails[:,:,0] += HINGE+37.927
        inner = abs(rails[:,:,1]-MID)<2
        assert np.all(inner.sum(1)==7)
        rails[:,:,1] = MID+side*np.where(inner,HALF+.065,3.59)
    write(fence,p.reshape(-1,3))
    write(knobs,q.reshape(-1,3))


def planting(town):
    import hedgerow
    source = [town.objects['Manoir • jardin • '+category+' | feuilleM']
              for category in ('lierre','feuillage des haies')]
    rng = np.random.default_rng(18407)
    a = hedgerow.scatter(source[0],31000,rng)
    b = hedgerow.scatter(source[1],9400,rng)
    all_leaves = np.concatenate([a,b])
    x,y,z = all_leaves.transpose(2,0,1)
    inside = ((x.min(1)>-85.4)&(x.max(1)<-66.2)&(y.min(1)>-76.35)&
              (y.max(1)<-73.6)&(z.max(1)<5.3))
    # Leave the doorway, wheels, rails and ladder carriage clear.
    safe = ((x.max(1)<-79.27)|(x.min(1)>-78.33)|(y.min(1)>-74.69))
    safe &= ((x.max(1)<-76.72)|(x.min(1)>-75.28)|(z.min(1)>2.1))
    leaves = all_leaves[inside&safe]
    count = len(leaves)
    pattern = np.array([[0,1,2],[0,2,3],[2,1,4],[3,2,4]])
    faces = pattern[None,:,:]+np.arange(count)[:,None,None]*5
    mesh = bpy.data.meshes.new('Garden · ivy tips')
    mesh.from_pydata(leaves.reshape(-1,3).tolist(),[],faces.reshape(-1,3).tolist())
    for key in ('feuilleM','oliveM','aiguillesDuParc'):
        mesh.materials.append(town.objects['Manoir • jardin • lierre | '+key].data.materials[0])
    mesh.polygons.foreach_set('material_index',np.repeat(rng.integers(0,3,count),4).astype(np.int32))
    mesh.update()
    obj = bpy.data.objects.new('Manoir • jardin • lierre | pousses',mesh)
    obj.color = source[0].color
    obj['leaf_count'] = count
    for s in source[0].users_scene:
        s.collection.objects.link(obj)
    print('Additional ivy leaves:',count)


def light(town):
    source = town.objects['184 · Сад у стены']
    for name,eye,aim,power,size,angle in [
        ('Pool',(-41.90,-40.44,3.24),(-44.68,-40.4,1.90),97.,.56,1.57),
        ('Path',(-39.71,-40.27,3.55),(-40.81,-40.39,.08),196.,.71,1.30),
        ('Arch',(-41.37,-40.38,2.82),(-44.91,-40.38,2.42),84.,.98,1.70),
    ]:
        data = bpy.data.lights.new('Bower / '+name,'SPOT')
        data.energy = power
        data.color = (.89,1.,.93)
        data.spot_size = angle
        data.spot_blend = .82
        data.shadow_soft_size = size
        data.volume_factor = .03
        spot = bpy.data.objects.new('Bower · '+name,data)
        for s in source.users_scene:
            s.collection.objects.link(spot)
        spot.location = eye
        spot.rotation_euler = (Vector(aim)-spot.location).to_track_quat('-Z','Y').to_euler()


def moss(town):
    walk = town.objects[WALK]
    for index in range(len(walk.data.materials)):
        shader = age(walk,index,(1.40,1.58,1.31),.63,area='Bower')
        tree = walk.data.materials[index].node_tree
        base = shader.inputs['Base Color']
        old = base.links[0].from_socket
        def node(kind, name, x):
            n = tree.nodes.new('ShaderNode'+kind)
            n.name = n.label = name
            n.location = shader.location+Vector((x,890))
            return n
        pos = node('NewGeometry','Town coordinates',-1150)
        noise = node('TexNoise','Wet lichen',-930)
        noise.inputs['Scale'].default_value = 7.
        noise.inputs['Detail'].default_value = 6
        noise.inputs['Roughness'].default_value = .70
        ramp = node('ValToRGB','Worn stone',-670)
        for e,t,rgb in zip(ramp.color_ramp.elements,(.32,.68),((.32,.41,.28),(1.37,1.31,1.40))):
            e.position = t
            e.color = (*rgb,1.)
        tint = node('MixRGB','Green patina',-330)
        tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1.
        link = tree.links.new
        link(pos.outputs['Position'],noise.inputs['Vector'])
        link(noise.outputs['Fac'],ramp.inputs['Fac'])
        link(ramp.outputs['Color'],tint.inputs[2])
        link(old,tint.inputs[1])
        link(tint.outputs[0],base)


def verify(town):
    assert town[FLAG]=='CXI'
    p = _coords(town.objects[IRON]).reshape(2,330,3)
    q = _coords(town.objects[KNOBS]).reshape(2,12,112,3)
    post = _coords(town.objects[POST])
    for side,group,balls in zip((-1,1),p,q):
        stems = group[:288].reshape(12,24,3)
        center = stems.mean(1)
        assert np.max(abs(center[:,:2]-balls.mean(1)[:,:2]))<.0001
        assert np.max(abs(center[:,0]-HINGE))<.0001
        assert np.max(abs(center[:,1]-MID-side*STEMS))<.0001
        assert max(abs(stems[:,:,2].min(1)))<.0001
        assert np.all(stems[:,:,2].max(1)>balls[:,:,2].min(1))
        shaft = post[(abs(post[:,0]-HINGE)<.13)&(abs(post[:,1]-MID-side*HALF)<.13)]
        assert shaft[:,2].min()<.001 and shaft[:,2].max()>3.95
        for rail in group[288:].reshape(3,14,3):
            delta = (rail[:,1]-MID)*side
            assert delta.min()<STEMS[0]<STEMS[-1]<delta.max()
            inner = rail[delta<1.3]
            assert len(inner)==7
            distance = np.linalg.norm(inner[:,:2]-[HINGE,MID+side*HALF],axis=1)
            assert max(distance)<.11
    for key in (IRON,KNOBS,POST,DETAIL):
        o = town.objects[key]
        triangles = _coords(o)[_faces(o)]
        z = triangles[:,:,2]
        low = triangles[(z.max(1)>.025)&(z.min(1)<2.15)]
        y = low[:,:,1]-MID
        assert np.all((y.min(1)>.85)|(y.max(1)<-.85)),key
    print('Hedge: 24 finials, six rail ends inside the post cores, 1.70 m clear of iron to 2.15 m')


def build(town):
    assert town.get('station_board')=='CX' and FLAG not in town
    fit(town)
    planting(town)
    for name in NAMES:
        age(town.objects[name],0,(1.22,1.17,1.07),.48,area='Bower')
    moss(town)
    light(town)
    for view in VIEWS:
        street_view(view)
    town[FLAG] = 'CXI'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXI')
