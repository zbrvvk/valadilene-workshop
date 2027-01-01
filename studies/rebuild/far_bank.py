"""CXXV. Expose the rocky rise and layered skyline across the canal.

Keep all sight lines in the same shared geometry. Preserve the dedicated
179 skyline in scene 04. The slope and tree heights are visual estimates.
"""
from pathlib import Path
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from slope import _coords, _write, _roots, LAYERS, CROWN
from verge import TWIGS
from math import sin,cos,pi
from mathutils import noise
import slope

FLAG = 'far_bank_profile'


def treeline(town):
    for obj in list(town.objects):
        if not (obj.name in {TWIGS,'Sapins • vallée.851'} or
                obj.name.startswith(('Pont • versant | ',
                                     'Pont • culées | ', 'Pont • rive nord | ')) and
                obj.name.split(' | ')[-1] in ('écorce','épines','aiguilles','ifPont','rouillePont')):
            continue
        p = _coords(obj)
        x,y,z = p.T
        q = p.copy()
        weight = np.clip((x-24)/2,0,1)*np.clip((49-x)/4,0,1)*np.clip((-y+1)/5,0,1)
        q[:,2] -= np.maximum(0,z-5.2)*.39*weight
        if obj.name == TWIGS:
            # Keep the two trees of the east bend and the distant fir.
            ids = [0,4,5]
            q.reshape(6,-1,3)[ids] = p.reshape(6,-1,3)[ids]
        print('CANOPY',obj.name,round(z.max(),2),round(q[:,2].max(),2))
        _write(obj,p,q)
    bpy.context.view_layer.update()
    _,axes = _roots(False)
    obj = town.objects[CROWN]
    p = _coords(obj)
    q = p.copy()
    x,y,z = p.T
    weight = np.clip((x-24)/2,0,1)*np.clip((49-x)/4,0,1)*np.clip((-y+1)/5,0,1)
    q[:,2] -= np.maximum(0,z-5.2)*.39*weight
    first = len(slope.STEMS['versant'])
    last = first+len(slope.STEMS['chemin des sources'])
    bands = (LAYERS,len(axes),-1,3)
    q.reshape(bands)[:,first:last] = p.reshape(bands)[:,first:last]
    for group,axis in zip(q.reshape(-1,76,63,3),axes*LAYERS):
        mid = group[:,:2].mean(axis=1)
        xy = np.column_stack([np.interp(mid[:,2],axis[:,2],axis[:,d]) for d in range(2)])
        delta = xy-mid[:,:2]
        group[:,:,:2] += delta[:,None,:]
    _write(obj,p,q)
    bpy.context.view_layer.update()


FALL = (.78,.60,.39)
def horizon():
    for i in range(3):
        o = bpy.data.objects['Crête '+str(1+i)]
        assert o.pass_index == 0
        o.pass_index = 211+i
    for s in bpy.data.scenes:
        if s.name[:2] not in ('01','08'):
            continue
        tree = s.node_tree
        z = tree.nodes['Math.004']
        port = tree.nodes['Blur'].inputs[0]
        p = z.outputs[0]
        for i,delta in enumerate(FALL):
            def node(k,x,y):
                n = tree.nodes.new('CompositorNode'+k)
                n.name = 'Range '+str(i+1)+' '+str(x)
                n.location = z.location.x+190*x, z.location.y-220*y
                return n
            mask = node('IDMask',-1,i+2)
            mask.index = 211+i
            tree.links.new(tree.nodes['Render Layers'].outputs['IndexOB'],mask.inputs[0])
            fade = node('Math',0,i+2)
            fade.operation = 'MULTIPLY'
            tree.links.new(mask.outputs[0],fade.inputs[0])
            fade.inputs[1].default_value = delta
            mix = node('Math',i+1,1)
            mix.operation = 'SUBTRACT'
            mix.use_clamp = True
            tree.links.new(p,mix.inputs[0])
            tree.links.new(fade.outputs[0],mix.inputs[1])
            p = mix.outputs[0]
        tree.links.new(p,port)
        # Separate empty sky from the three mountain ranges. The old
        # constant fog colour erased every surface beyond 136 metres.
        s.view_layers[0].use_pass_z = True
        layer = tree.nodes['Render Layers']
        depth = tree.nodes.new('CompositorNodeMath')
        depth.name = 'Sky beyond hills'
        depth.operation = 'GREATER_THAN'
        depth.inputs[1].default_value = 980.
        depth.location = z.location.x+610,z.location.y-700
        tree.links.new(layer.outputs['Depth'],depth.inputs[0])
        tint = tree.nodes.new('CompositorNodeMixRGB')
        tint.name = 'High cloud'
        tint.location = z.location.x+870,z.location.y-625
        tint.inputs[1].default_value = (.54,.56,.63,1)
        tint.inputs[2].default_value = (.85,.935,1.06,1)
        tree.links.new(depth.outputs[0],tint.inputs[0])
        tree.links.new(tint.outputs[0],tree.nodes['Mix'].inputs[2])


SCARP = 'Canal · east escarpment'
def escarpment(town):
    # Overlapping inclined beds of rock rising from the old abutment.
    # The lower ellipsoids enter the existing terrain along the canal.
    vertices,faces,slots = [],[],[]
    beds = [(29.95,-16.5,1.45,3.41,4.54,3.83,.11),
            (31.87,-19.3,1.88,3.52,4.94,4.94,.18),
            (28.66,-18.1,1.86,2.66,3.58,2.56,.17),
            (29.45,-14.61,1.12,2.48,2.55,2.74,.08),
            (28.94,-20.36,1.5,1.84,3.19,2.23,.26),
            (27.14,-16.85,.54,1.84,2.58,2.57,.19)]
    def layer(cx,cy,cz,dx,dy,dz,grade):
        n,m = 110,54
        def point(a,h):
            def broad(t):
                return np.sign(t)*abs(t)**.81
            x,y,z = broad(cos(h)*cos(a)), broad(cos(h)*sin(a)), broad(sin(h))
            u,v,w = cx+dx*x,cy+dy*y,cz+dz*z
            r = .255*noise.fractal((u*.62,v*.83,w*.95),1.,2.,5,noise_basis='PERLIN_NEW')
            bevel = .045*sin((w-u*.4+v*.23+r)*14)
            f = 1.+r*.44+bevel
            vertices.append((cx+dx*x*f,cy+dy*y*f,cz+dz*z*f+grade*x*dx+.24*sin(v)))
            return len(vertices)-1
        def ring(j):
            if j in (0,m):
                return [point(0.,(j/m-.5)*pi)]*n
            return [point(2*pi*i/n,(j/m-.5)*pi) for i in range(n)]
        base = ring(0)
        for j in range(1,m+1):
            top = ring(j)
            for i in range(n):
                face = tuple(dict.fromkeys([base[i-1],base[i],top[i],top[i-1]]))
                faces.append(face)
                slots.append(1 if j/m > .74+.085*sin(i*.36+j*.24) else 0)
            base = top
    for bed in beds:
        layer(*bed)
    mesh = bpy.data.meshes.new(SCARP)
    mesh.from_pydata(vertices,[],faces)
    mesh.materials.append(bpy.data.materials[slope.STONE])
    top = bpy.data.materials[slope.STONE].copy()
    top.name = 'Canal · lichen on schist'
    ramp, = [n for n in top.node_tree.nodes if n.type=='VALTORGB']
    for e,rgb in zip(ramp.color_ramp.elements,[(.014,.018,.012),(.072,.075,.044),(.159,.178,.117)]):
        e.color = (*rgb,1.)
    mesh.materials.append(top)
    mesh.polygons.foreach_set('material_index',np.array(slots,np.int32))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
    mesh.update()
    assert not mesh.validate()
    obj = bpy.data.objects.new(SCARP,mesh)
    for coll in town.objects[slope.CROWN].users_collection:
        coll.objects.link(obj)
    bpy.context.view_layer.update()
GROVE = 'Canal · far slope '
ROW = ((34.32,-19.6,12.7), (32.5,-21.3,14.2), (33.84,-22.57,13.8),
       (33.53,-24.07,15.15), (33.06,-24.88,13.2), (32.27,-23.16,11.18))


def firs(town,create):
    from mathutils import Matrix
    land = slope._surface()
    for i,(x,y,h) in enumerate(ROW):
        hit = land.ray_cast((x,y,23),(0,0,-1),31)[0]
        assert hit and hit.z > 0, (i,hit)
        name = GROVE+str(1+i)
        if create:
            src = town.objects['Sapins • vallée.802']
            obj = src.copy()
            obj.name = name
            p = _coords(src)
            # Original trunk tapers to one tip. Register the lower ring,
            # including a short buried section on the inclined slab.
            base = p[abs(p[:,2]-p[:,2].min())<.001].mean(0)
            height = (h-hit.z+.48)/np.ptp(p[:,2])
            width = min(1.42,height)*(.88+.055*(i%4))
            obj.matrix_world = (Matrix.Translation((x,y,hit.z-.48)) @
                                Matrix.Rotation(i*2.391,4,'Z') @
                                Matrix.Diagonal((width,width,height,1.)) @
                                Matrix.Translation(-base) @ src.matrix_world)
            for coll in town.objects[CROWN].users_collection:
                coll.objects.link(obj)
            bpy.context.view_layer.update()
        p = _coords(town.objects[name])
        assert abs(p[:,2].max()-h) < .001
        assert p[:,2].min() < hit.z-.4
        assert np.linalg.norm(p[abs(p[:,2]-p[:,2].min())<.001,:2].mean(0)-[x,y])<.001


def verify(town):
    from mathutils.bvhtree import BVHTree
    assert town.get(FLAG) == 'CXXV'
    obj = town.objects[SCARP]
    p = _coords(obj)
    assert p.shape == (6*(110*53+2),3)
    assert p[:,1].max() < -11.47 and p[:,0].min() > 24.
    assert p[:,2].max() > 6.5
    ground = slope._surface()
    stone = BVHTree.FromPolygons(p,[tuple(f.vertices) for f in obj.data.polygons])
    counts = np.bincount([a//(110*54) for a,b in stone.overlap(ground)],minlength=6)
    assert np.all(counts>0),counts
    assert 14.3 < _coords(slope._object('versant','écorce'))[:,2].max() < 14.5
    for i in range(3):
        assert town.objects['Crête '+str(i+1)].pass_index == 211+i
    for scene in bpy.data.scenes:
        if scene.name[:2] in ('01','08'):
            nodes = scene.node_tree.nodes
            assert nodes['Blur'].inputs[0].links[0].from_node == nodes['Range 3 3']
            assert nodes['Mix'].inputs[2].links[0].from_node == nodes['High cloud']
            for i,value in enumerate(FALL):
                assert abs(nodes['Range '+str(i+1)+' 0'].inputs[1].default_value-value)<1e-6
    print('Canal escarpment, rock and soil contacts',counts,'summit',round(p[:,2].max(),3))
    firs(town,False)
    return set()


def build(town):
    assert town.get('street_scale') and not town.get(FLAG)
    treeline(town)
    horizon()
    escarpment(town)
    firs(town,True)
    town[FLAG] = 'CXXV'
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXV')
