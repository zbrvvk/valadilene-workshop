"""Factory entrance in 066. Keep the footprint, arch and post centres fixed."""
import sys
from pathlib import Path
import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bridge import _islands
from portico import coordinates, local, POSTS, DECK, DETAILS
from station_name import write, age
from turn import _coords

FLAG = 'factory_threshold'
KEY = 'Manufacture • auvent | pierreV'
AREA = 'CXVIII · Portail'
VIEWS = ()
MASONRY = ('Manufacture • façade de la rivière | dalleV',
           'Rivière • relief | pierre','Rivière • relief | humide',
           'Rivière • relief | calcaire','Rivière • relief | ocre')


def stone(town):
    origin,axes = coordinates(town)
    obj = town.objects[KEY]
    p = local(obj,origin,axes)
    assert len(p)==80 and p[:-8,2].max()<.03
    q = p[-8:]
    assert np.allclose(q.min(0),[-.198,-.0255,3.7795],atol=.001)
    assert np.allclose(q.max(0),[.198,.2215,4.2985],atol=.001)
    high = q[:,2]>4.
    q[:,0] = np.sign(q[:,0])*np.where(high,.315,.206)
    q[:,1] = np.where(q[:,1]>.1,.244,q[:,1])
    q[:,2] = np.where(high,4.493,3.732)
    world = _coords(obj)
    world[-8:,:2] = q[:,:2]@axes+origin
    world[-8:,2] = q[:,2]
    obj.data = obj.data.copy()
    write(obj,world)
    finish(obj,np.arange(72,80),(.275,.29,.32),.79)
    for f in obj.data.polygons:
        if f.vertices[0]>=72:
            f.use_smooth = False


def finish(obj,indices,tint,roughness,metal=None):
    """Change only complete selected islands. Other buildings share the slots."""
    if obj.data.users>1:
        obj.data = obj.data.copy()
    mesh = obj.data
    selected = set(indices)
    faces = [f for f in mesh.polygons if f.vertices[0] in selected]
    assert faces and all(f.material_index==0 and selected.issuperset(f.vertices) for f in faces)
    slot = len(mesh.materials)
    mesh.materials.append(mesh.materials[0])
    age(obj,slot,tint,roughness,metal,AREA)
    for f in faces:
        f.material_index = slot
    mesh.update()


def surround(town):
    origin,axes = coordinates(town)
    for key in MASONRY+DETAILS:
        obj = town.objects[key]
        p = local(obj,origin,axes)
        indices = []
        for g in _islands(obj.data):
            a,b,c = p[g].min(0)
            x,y,z = p[g].max(0)
            if key in MASONRY:
                if a> -2.04 and x<2.04 and b>-.35 and y<.21 and c>-.14 and z<4.63:
                    indices.extend(g)
            elif (min(abs(a),abs(x))>1.67 and max(abs(a),abs(x))<2.16 and a*x>0
                  and b>-.10 and y<2.19 and c>.08 and z<3.815):
                indices.extend(g)
        if not indices:
            continue
        if key in MASONRY:
            finish(obj,indices,(.34,.295,.275),.8)
        else:
            finish(obj,indices,(.57,.44,.41),.61,.54)
            town.objects[POSTS].data.materials[DETAILS.index(key)] = obj.data.materials[-1]
        print('Portail',key,len(indices),flush=True)


def paving(town):
    """One continuous field across the 72 slabs, with slight block variation."""
    obj = town.objects[DECK]
    obj.data = obj.data.copy()
    mesh = obj.data
    p = local(obj,*coordinates(town))
    blocks = list(_islands(mesh))[:72]
    assert len(blocks)==72 and all(len(g)==8 and p[g,2].max()<.1 for g in blocks)
    assert max(max(g) for g in blocks)==575
    mat = bpy.data.materials.new(AREA+' · grès')
    mat.use_nodes = True
    tree = mat.node_tree
    def node(kind,x,y):
        n = tree.nodes.new('ShaderNode'+kind)
        n.location = x,y
        return n
    link = tree.links.new
    bs = tree.nodes.get('Principled BSDF')
    geo = node('NewGeometry',-1380,210)
    grain = node('TexNoise',-1090,-170)
    weather = node('TexNoise',-1090,240)
    for n,scale,rough in ((grain,67.,.69),(weather,1.48,.72)):
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 6.
        n.inputs['Roughness'].default_value = rough
        link(geo.outputs['Position'],n.inputs['Vector'])
    ramp = node('ValToRGB',-790,260)
    link(weather.outputs[0],ramp.inputs[0])
    colours = ramp.color_ramp.elements
    colours.remove(colours[1])
    for i,(t,r,g,b) in enumerate(((.30,.048,.046,.032),(.445,.108,.092,.066),
                                  (.56,.164,.140,.095),(.635,.098,.104,.054),
                                  (.74,.053,.062,.028))):
        el = colours.new(t) if i else colours[0]
        el.position = t
        el.color = r,g,b,1.
    attr = node('Attribute',-740,530)
    attr.attribute_name = 'Ledge tone'
    mult = node('MixRGB',-412,268)
    mult.blend_type = 'MULTIPLY'
    mult.inputs[0].default_value = 1.
    link(ramp.outputs[0],mult.inputs[1])
    link(attr.outputs['Fac'],mult.inputs[2])
    # Interpolated coordinates keep the dark seams attached to these stones.
    edge = mesh.attributes.new('Slab offset','FLOAT_VECTOR','POINT')
    for g in blocks:
        centre = p[g,:2].mean(0)
        for vertex in g:
            u,v = (p[vertex,:2]-centre)/(.310,.245)
            edge.data[vertex].vector = u,v,0.
    offset = node('Attribute',-1400,930)
    offset.attribute_name = 'Slab offset'
    dist = node('VectorMath',-1170,930)
    dist.operation = 'ABSOLUTE'
    link(offset.outputs['Vector'],dist.inputs[0])
    uv = node('SeparateXYZ',-955,930)
    link(dist.outputs[0],uv.inputs[0])
    peak = node('Math',-748,930)
    peak.operation = 'MAXIMUM'
    for i in range(2):
        link(uv.outputs[i],peak.inputs[i])
    falloff = node('MapRange',-520,930)
    for i,v in enumerate((.91,1.,.82,.29),1):
        falloff.inputs[i].default_value = v
    link(peak.outputs[0],falloff.inputs[0])
    patina = node('MixRGB',-245,570)
    patina.blend_type = 'MULTIPLY'
    patina.inputs[0].default_value = 1.
    link(mult.outputs[0],patina.inputs[1])
    link(falloff.outputs[0],patina.inputs[2])
    link(patina.outputs[0],bs.inputs['Base Color'])
    rough = node('MapRange',-420,-20)
    for i,v in enumerate((.29,.64,.38,.76),1):
        rough.inputs[i].default_value = v
    link(weather.outputs[0],rough.inputs[0])
    link(rough.outputs[0],bs.inputs['Roughness'])
    bump = node('Bump',-397,-312)
    bump.inputs['Strength'].default_value = .46
    bump.inputs['Distance'].default_value = .003
    link(grain.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    tone = mesh.attributes.new('Ledge tone','FLOAT','FACE')
    idx = len(mesh.materials)
    mesh.materials.append(mat)
    for f in mesh.polygons:
        i = f.vertices[0]//8
        if i<72:
            assert all(v//8==i for v in f.vertices)
            f.material_index = idx
            f.use_smooth = False
            tone.data[f.index].value = .92+.16*((i*37+9)%23)/22
    mesh.update()


def verify(town):
    assert town[FLAG]=='CXVIII'
    p = local(town.objects[KEY],*coordinates(town))
    for z,w in ((3.732,.412),(4.493,.630)):
        q = p[abs(p[:,2]-z)<.0001]
        assert len(q)==4 and abs(np.ptp(q[:,0])-w)<.0001
        assert abs(q[:,1].max()-.244)<.0001
    m = town.objects[DECK].data
    assert m.materials[-1].name.startswith(AREA)
    assert len(m.attributes['Slab offset'].data)==len(m.vertices)
    tones = m.attributes['Ledge tone']
    faces = [f for f in m.polygons if f.material_index==len(m.materials)-1]
    assert len(faces)==72*12 and not any(f.use_smooth for f in faces)
    assert max(max(f.vertices) for f in faces)==575
    assert all(.91<tones.data[f.index].value<1.09 for f in faces)
    print('Portail: tapered key, 72 paving stones. Facing depth 0.244 m.',flush=True)


def build(town):
    assert town.get('factory_portico') and not town.get(FLAG)
    stone(town)
    surround(town)
    paving(town)
    town[FLAG] = 'CXVIII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXVIII')
