"""Fit broken rock and grass to the road below the bell tower (179).

The silhouette and direction of the strata are inferred. No camera,
church wall, bed, paving width or original shoulder edge is moved.
"""
from pathlib import Path
import sys
from math import sin, cos, pi

import bpy
import numpy as np
from mathutils import noise
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import _islands
from turn import _coords, _faces
from slope import _write
import climb_edge as hill

FLAG = 'broken_slope'
SLABS = 'Climb · split rock'
TUFTS = 'Climb · grass in fissures'
# x, y, z, three radii, strike. Highest layers recede from the paving.
BEDS = (
    (59.94,-5.13,1.20,1.70,1.58,1.48,-.46),
    (59.64,-6.09,.68,.74,.40,.34,-.21),
    (59.41,-6.00,.93,.64,.34,.30,-.42),
    (59.36,-5.89,1.22,.61,.48,.28,-.33),
    (59.70,-6.25,1.14,.54,.44,.32,-.35),
    (59.95,-6.45,1.30,.65,.43,.28,-.34),
    (60.12,-6.62,1.00,.76,.42,.27,-.28),
    (60.60,-7.00,1.14,.79,.43,.41,-.36),
    (60.16,-6.39,1.59,.74,.46,.28,-.42),
    (60.20,-6.21,1.88,.67,.52,.26,-.21),
    (60.78,-6.81,1.64,.73,.47,.36,-.26),
    (61.17,-7.12,1.45,.68,.49,.33,-.15),
    (61.59,-7.41,1.26,.66,.41,.28,-.14),
    (61.64,-7.32,1.66,.66,.38,.33,-.25),
    (60.05,-5.36,1.68,1.76,1.59,1.18,-.35),
    (60.86,-5.48,1.60,1.89,1.73,1.12,-.68),
    (61.40,-5.60,1.48,1.75,1.94,1.19,-.52),
    (60.22,-6.18,1.37,1.41,1.14,.96,-.48),
    (59.83,-5.92,1.29,1.65,.99,.79,-.73),
    (59.53,-5.77,1.08,1.31,.84,.64,-.64),
    (59.69,-6.27,.96,1.27,.72,.47,-.53),
    (60.58,-6.87,1.21,1.13,.46,.63,-.54),
    (62.60,-6.32,1.81,1.79,1.19,1.31,-.58),
    (65.43,-6.50,2.45,1.73,1.43,1.02,-.29),
    (66.77,-6.94,2.46,1.62,1.32,1.22,-.39),
    (67.87,-7.16,2.73,1.64,1.02,1.08,-.34),
    (64.83,-12.45,2.51,1.39,.87,.84,.46),
    (65.89,-12.86,2.82,1.86,1.13,1.14,.50),
    (67.46,-12.47,2.72,1.67,1.27,1.19,.56),
    (68.64,-12.56,2.93,1.23,1.05,.79,.29),
    (69.41,-12.81,2.80,1.84,1.19,.89,.50),
    (70.96,-13.08,2.61,1.58,1.07,.90,.43),
)


def material(index):
    mat = bpy.data.materials.new('Climb · '+('slate','ochre seam','wet ledge')[index])
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    b = nodes.get('Principled BSDF')
    def node(kind,x,y):
        n = nodes.new('ShaderNode'+kind)
        n.location = x,y
        return n
    pos = node('NewGeometry',-2050,480).outputs['Position']
    warp = node('VectorRotate',-1830,410)
    warp.rotation_type = 'Y_AXIS'
    warp.inputs['Angle'].default_value = -.37
    link(pos,warp.inputs['Vector'])
    stretch = node('VectorMath',-1610,420)
    stretch.operation = 'MULTIPLY'
    stretch.inputs[1].default_value = (1.16,1.24,2.55)
    link(warp.outputs[0],stretch.inputs[0])
    def noise_at(coord,y,scale):
        n = node('TexNoise',-1370,y)
        link(coord,n.inputs[0])
        for k,v in [('Scale',scale),('Detail',6.5),('Roughness',.68),('Distortion',.38)]:
            n.inputs[k].default_value = v
        return n.outputs['Fac']
    band = noise_at(stretch.outputs[0],540,2.4)
    pores = noise_at(pos,110,43.)
    moss = noise_at(pos,-330,2.)
    def mix(a,c,fac,x,y):
        n = node('MixRGB',x,y)
        for k,v in enumerate((fac,a,c)):
            if isinstance(v,bpy.types.NodeSocket):
                link(v,n.inputs[k])
            else:
                n.inputs[k].default_value = v
        return n.outputs[0]
    relief = mix(band,pores,.36,-1090,350)
    ramp = node('ValToRGB',-863,448)
    r = ramp.color_ramp
    r.elements[0].position = .33
    r.elements[0].color = (.008,.009,.007,1)
    r.elements[1].position = .70
    r.elements[1].color = (.18,.175,.125,1)
    r.elements.new(.43).color = (.032,.03,.025,1)
    r.elements.new(.54).color = ((.075,.078,.065,1),(.084,.082,.070,1),(.077,.085,.08,1))[index]
    r.elements.new(.58).color = (.058,.062,.057,1)
    link(relief,ramp.inputs[0])
    cover = node('MapRange',-805,-150)
    cover.inputs[1].default_value = .50
    cover.inputs[2].default_value = .635
    cover.inputs[4].default_value = .78
    link(moss,cover.inputs[0])
    link(mix(ramp.outputs[0],(.047,.053,.020,1),cover.outputs[0],-481,320),b.inputs['Base Color'])
    bump = node('Bump',-400,-152)
    bump.inputs['Distance'].default_value = .025
    bump.inputs['Strength'].default_value = .72
    link(relief,bump.inputs['Height'])
    link(bump.outputs[0],b.inputs['Normal'])
    link(moss,b.inputs['Roughness'])
    return mat


def mesh(town,name,verts,faces,slots,mats):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in mats:
        data.materials.append(m)
    data.polygons.foreach_set('material_index',np.array(slots,np.int32))
    data.update()
    obj = bpy.data.objects.new(name,data)
    for coll in town.objects[hill.SOIL].users_collection:
        coll.objects.link(obj)
    return obj


def outcrops(town):
    soil = town.objects[hill.SOIL]
    p = _coords(soil)
    core, = [g for g in _islands(soil.data) if len(g)==112 and
             np.linalg.norm(p[g].mean(0)-[59.92,-5.31,1.24])<.03]
    q = p.copy()
    q[core,0] = 60.18+.78*(p[core,0]-59.92)
    q[core,1] = -5.08+.76*(p[core,1]+5.31)
    q[core,2] = p[core,2]*.81
    _write(soil,p,q)
    bed = _coords(town.objects[hill.BED]).reshape(88,4,3)
    verts,faces,slots = [],[],[]
    steps,rings = 52,23
    def shape(v):
        return np.copysign(abs(v)**.69,v)
    for j,(x,y,z,a,b,h,angle) in enumerate(BEDS):
        first = len(verts)
        side = 0 if y> -9 else 1
        sign = 1-2*side
        for k in range(rings):
            lat = pi*((k+.34)/(rings-.32)-.5)
            w = shape(sin(lat))
            for i in range(steps):
                t = 2*pi*i/steps
                u = shape(cos(t)*cos(lat))
                v = shape(sin(t)*cos(lat))
                X = x+a*u*cos(angle)-b*v*sin(angle)+.14*w
                Y = y+b*v*cos(angle)+a*u*sin(angle)+.13*sign*w
                Z = z+h*w-.12*(X-x)+sign*.16*(Y-y)
                # Following bedding planes, break the faces at two scales.
                sample = (X+11.3*j,Y*1.22,Z*3.4+.78*X)
                seam = abs(noise.noise(sample,noise_basis='PERLIN_ORIGINAL'))
                r = .132*noise.noise((X*4,Y*3,Z*5))-.35*seam
                if j==0 or 14<=j<=21:
                    X += .18
                    Y += .20
                    Z -= .07
                X += r*u
                Y += r*v
                Z += r*w
                edge = np.interp(X,bed[:,side,0],bed[:,side,1])
                dist = sign*(Y-edge)
                if dist<.32:
                    Y = edge+sign*(.07+.25*np.exp((dist-.32)/.35))
                verts.append((X,Y,Z))
        for k in range(rings-1):
            for i in range(steps):
                l = first+steps*k+i
                r = first+steps*k+(i+1)%steps
                faces.append((l,r,r+steps,l+steps))
                slots.append(j%3)
        faces.extend([tuple(first+i for i in reversed(range(steps))),
                      tuple(first+steps*(rings-1)+i for i in range(steps))])
        slots.extend([j%3,j%3])
    obj = mesh(town,SLABS,verts,faces,slots,[material(i) for i in range(3)])
    for f in obj.data.polygons:
        f.use_smooth = len(f.vertices)==4
    return obj


def grass(town,obj):
    rng = np.random.default_rng(179)
    mats = []
    for name,rgb in (('straw',(.205,.165,.072)),('bog',(.063,.072,.022)),
                     ('olive',(.112,.107,.043)),('ash',(.167,.172,.087))):
        mat = bpy.data.materials.new('Climb · '+name)
        mat.use_nodes = True
        b = mat.node_tree.nodes.get('Principled BSDF')
        b.inputs['Base Color'].default_value = (*rgb,1.)
        b.inputs['Roughness'].default_value = .72
        mats.append(mat)
    tree = BVHTree.FromPolygons(_coords(obj),_faces(obj),all_triangles=True)
    verts,faces,slots = [],[],[]
    for x,y,z,a,b,h,angle in BEDS:
        for xx,yy in rng.uniform((x-a,y-b),(x+a,y+b),(540,2)):
            hit,n,_,_ = tree.ray_cast((xx,yy,7),(0,0,-1),7)
            if not hit or n.z<.46:
                continue
            shade = noise.noise((xx*1.63,yy*1.8,hit.z*.62))
            if shade<.075:
                continue
            for j in range(4):
                X,Y = rng.normal((xx,yy),.039)
                pos,normal,_,_ = tree.ray_cast((X,Y,7),(0,0,-1),7)
                if not pos or normal.z<.41:
                    continue
                Z = pos.z-.012
                az = rng.uniform(0,2*pi)
                dx,dy = cos(az),sin(az)
                w = rng.uniform(.002,.006)
                height = rng.uniform(.037,.135)*(.52+shade)
                r = rng.uniform(.014,.069)
                start = len(verts)
                verts.extend([(X-dy*w,Y+dx*w,Z),(X+dy*w,Y-dx*w,Z),
                              (X+.24*r*dx-dy*w*.65,Y+.24*r*dy+dx*w*.65,Z+height*.62),
                              (X+.24*r*dx+dy*w*.65,Y+.24*r*dy-dx*w*.65,Z+height*.62),
                              (X+r*dx+.045,Y+r*dy,Z+height)])
                faces.extend([(start,start+1,start+3,start+2),(start+2,start+3,start+4)])
                slots.extend([int(rng.choice(4,p=[.16,.27,.40,.17]))]*2)
    mesh(town,TUFTS,verts,faces,slots,mats)


def fir(town):
    # The existing trunk stays seated. Let the low crown lean out over
    # the bank rather than filling the right half of the bend.
    obj = town.objects[hill.FIR]
    p = _coords(obj)
    q = p.copy()
    x,y = p[:9,:2].mean(0)
    t = np.clip((p[:,2]-p[:,2].min()-.65)/2.8,0,1)
    q[:,1] -= .47*t
    q[:,0] += .11*t
    q[:,1] -= .16*(p[:,1]-y)*t
    _write(obj,p,q)


def lower_spur(town):
    # Camera 102 stood inside the forward spur. Cut the bank back to a
    # sloping shelf, retaining the rear summit and all six buried feet.
    import far_bank
    obj = town.objects[far_bank.SCARP]
    p = _coords(obj)
    q = p.copy()
    x,y,z = p.T
    w = np.clip((32.1-x)/2.,0,1)*np.clip((y+18.8)/3.3,0,1)
    cap = 4.34+.55*(x-30)-.5*(y+15)
    q[:,2] -= np.maximum(0,z+1)*w*np.clip((6.0-cap)/6.8,0,.85)
    _write(obj,p,q)
    # Continue the same stone across the two exposures of the ridge.
    if obj.data.users>1:
        obj.data = obj.data.copy()
    obj.data.materials[0] = town.objects[SLABS].data.materials[0]
    obj.data.materials[1] = town.objects[SLABS].data.materials[1]


def sightlines(town):
    from mathutils import Vector
    import far_bank
    from mill_rays import ray
    def tree(key):
        obj = town.objects[key]
        return BVHTree.FromPolygons(_coords(obj),_faces(obj),all_triangles=True)
    rock = tree(far_bank.SCARP)
    road = tree('Pont • voûte | voiePont')
    water = tree('Canal • eau courante')
    cam, = [c for c in town.objects if c.type=='CAMERA' and c.name.startswith('102 ·')]
    counts = [0,0]
    for u in range(10,800,24):
        for v in range(10,600,24):
            origin,direction = map(Vector,ray(cam,town,(u,v)))
            assert rock.ray_cast(origin,direction,7.)[0] is None,(u,v)
            for j,target in enumerate((road,water)):
                counts[j] += int(target.ray_cast(origin,direction,45.)[0] is not None)
    assert counts[0]>140 and counts[1]>90,counts
    print('102: 825 rays clear of the near spur. Deck and water intersections',counts)


def verify(town):
    assert town.get(FLAG)=='CXXVIII'
    sightlines(town)
    slabs = town.objects[SLABS]
    p = _coords(slabs)
    groups = list(_islands(slabs.data))
    assert len(groups)==len(BEDS)
    bed = _coords(town.objects[hill.BED]).reshape(88,4,3)
    soil = town.objects[hill.SOIL]
    base = BVHTree.FromPolygons(_coords(soil),_faces(soil),all_triangles=True)
    ground = set()
    links = []
    for i,ids in enumerate(groups):
        side = 0 if p[ids,1].mean()>-9 else 1
        d = (p[ids,1]-np.interp(p[ids,0],bed[:,side,0],bed[:,side,1]))*(1-2*side)
        assert d.min()>.065
    faces = _faces(slabs)
    trees = []
    for i,ids in enumerate(groups):
        pick = np.isin(faces[:,0],ids)
        tri = faces[pick]
        unique,inv = np.unique(tri.ravel(),return_inverse=True)
        tree = BVHTree.FromPolygons(p[unique],inv.reshape(-1,3),all_triangles=True)
        if tree.overlap(base):
            ground.add(i)
        for j,t in enumerate(trees):
            if tree.overlap(t):
                links.append((j,i))
        trees.append(tree)
    for _ in groups:
        for a,b in links:
            if a in ground or b in ground:
                ground.update((a,b))
    assert len(ground)==len(groups),set(range(len(groups)))-ground
    rock = BVHTree.FromPolygons(p,faces,all_triangles=True)
    blades = _coords(town.objects[TUFTS]).reshape(-1,5,3)
    assert len(blades)>2000
    for x,y,z in blades[:,:2].mean(1):
        hit = rock.ray_cast((x,y,7),(0,0,-1),7)[0]
        assert hit and abs(hit.z-z-.012)<.0005
    print('Climb: supported beds',len(groups),'grass roots',len(blades))
    return set()


def build(town):
    assert town.get('hotel_bend') and not town.get(FLAG)
    obj = outcrops(town)
    grass(town,obj)
    fir(town)
    for name in ('Beffroi • lacets | Paves','Beffroi • lacets | Dalle'):
        o = town.objects[name]
        if o.data.users>1:
            o.data = o.data.copy()
        mat = o.data.materials[0].copy()
        n = mat.node_tree.nodes
        link = mat.node_tree.links.new
        b = next(v for v in n if v.type=='BSDF_PRINCIPLED')
        tex = n.new('ShaderNodeTexNoise')
        tex.location = (-1240,1120)
        tex.inputs['Scale'].default_value = 6.4
        tex.inputs['Detail'].default_value = 6.8
        tex.inputs['Roughness'].default_value = .73
        pos = n.new('ShaderNodeNewGeometry')
        pos.location = (-1520,1160)
        link(pos.outputs['Position'],tex.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.location = (-980,1160)
        a,c = ramp.color_ramp.elements
        a.position,c.position = .38,.63
        a.color,c.color = (.115,.121,.10,1),(.85,.83,.82,1)
        link(tex.outputs['Fac'],ramp.inputs[0])
        tint = n.new('ShaderNodeMixRGB')
        tint.location = (-660,1060)
        tint.blend_type = 'MULTIPLY'
        tint.inputs[0].default_value = .89
        link(b.inputs['Base Color'].links[0].from_socket,tint.inputs[1])
        link(ramp.outputs[0],tint.inputs[2])
        link(tint.outputs[0],b.inputs['Base Color'])
        o.data.materials[0] = mat
    lower_spur(town)
    town[FLAG] = 'CXXVIII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXVIII')
