"""Fair the carriageway at the hotel. Dimensions are in model metres.

The bend is a proposal between two visible ends. The apron retains its
level outer boundary. Only the road side of the existing blocks moves.
"""
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import junction
import street_scale as road
from turn import _coords, _faces
from bridge import _islands
from slope import _write


FLAG = 'hotel_bend'
END = 1.17832
START = junction.WEST


def north(x):
    if x < START or x >= END:
        return road.north(x)
    return -4.18 - .2195*road.smooth((x-START)/(END-START))


def fit(town):
    for name in (junction.RIM, junction.PAVEMENT, road.ROAD):
        obj = town.objects[name]
        assert obj.parent is None and not obj.modifiers
        p = _coords(obj)
        q = p.copy()
        for v in q:
            x,y,z = v
            if x <= START or x >= END or y >= -3.62:
                continue
            old = road.north(x)
            if name == road.ROAD:
                base = road.south(x)-.04
                weight = (y-base)/(old+.035-base)
            else:
                if y < old-.24:
                    continue
                anchor = -3.764+.144*road.smooth((x+4.)/1.5)
                weight = np.clip((anchor-y)/(anchor-old-.115),0,1)
            v[1] += weight*(north(x)-old)
        _write(obj,p,q)
        if name == road.ROAD:
            attr = obj.data.attributes['Roadside']
            fades = [1.-np.clip(min(y-road.south(x),north(x)-y)/1.1,0,1) for x,y,z in q]
            attr.data.foreach_set('value',np.asarray(fades,np.float32))

    for obj in town.objects:
        if not obj.name.startswith(('Pont • terre humide | ','Pont • mobilier des rives | ')):
            continue
        if obj.name in (junction.RIM,junction.PAVEMENT,road.FLAGS) or obj.hide_render:
            continue
        p = _coords(obj)
        x,y,z = p.T
        mask = (x>START)&(x<END)&(y>-6)&(y<-3.7)&(z<.17)
        if not mask.any():
            continue
        q = p.copy()
        for group in _islands(obj.data):
            if not mask[group].any() or p[group,2].max()>.24:
                continue
            xx,yy,zz = p[group].mean(0)
            if abs(yy-road.north(xx))<.54:
                q[group,1] += north(xx)-road.north(xx)
        if not np.array_equal(p,q):
            _write(obj,p,q)


def taper(town):
    # Reuse each course of sandstone laid in junction.py. Fan the rows to
    # the new edge, then let individual stones break through the roadbed
    # by different amounts. This keeps the change of surface irregular.
    obj = town.objects[junction.SETTS]
    p = _coords(obj)
    q = p.copy()
    rng = np.random.default_rng(102)
    for stone in q.reshape(-1,12,3):
        cx,cy,cz = stone.mean(0)
        fade = road.smooth((cx+4.95)/3.9)
        wear = .006 + .004*np.sin(3.6*cy+cx) + rng.uniform(-.006,.006)
        end = -2.05 + .63*np.sin(cy*2.2) + rng.uniform(-.69,.69)
        amount = road.smooth((cx+4.3)/1.5)*road.smooth((end-cx)/1.4)
        for v in stone:
            x,y,z = v
            a,b = junction.limits(x)
            v[1] = road.south(x)+(y-a)*(north(x)-road.south(x))/(b-a)
            if z > -.04:
                t = (y-a)/(b-a)
                top = (.028+.072*t*(1-t))*road.smooth((x+7.73)/7.2)
                v[2] += fade*amount*(top+wear)
    _write(obj,p,q)



def rain(town):
    # Share the same physical texture scale over both meshes. Object-space
    # coordinates would reset the aggregate at the end of the camber.
    mat = bpy.data.materials.new('Grand-Rue · wet granite fines')
    mat.use_nodes = True
    nodes,links = mat.node_tree.nodes,mat.node_tree.links
    bsdf = next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
    def node(kind,x,y):
        n = nodes.new('ShaderNode'+kind)
        n.location = (x,y)
        return n
    def plug(s,v):
        if isinstance(v,bpy.types.NodeSocket):
            links.new(v,s)
        else:
            s.default_value = v
    def tint(value,low,high,lo,hi,x,y):
        n = node('ValToRGB',x,y)
        a,b = n.color_ramp.elements
        a.position,b.position = lo,hi
        a.color,b.color = (*low,1),(*high,1)
        plug(n.inputs[0],value)
        return n.outputs[0]
    def mix(a,b,t,x,y,mode='MIX'):
        n = node('MixRGB',x,y)
        n.blend_type = mode
        for s,v in zip(n.inputs,(t,a,b)):
            plug(s,v)
        return n.outputs[0]
    p = node('NewGeometry',-2090,40).outputs['Position']
    def grit(scale,y):
        n = node('TexNoise',-1840,y)
        plug(n.inputs['Vector'],p)
        plug(n.inputs['Scale'],scale)
        plug(n.inputs['Detail'],5.5)
        plug(n.inputs['Roughness'],.68)
        return n.outputs['Fac']
    washes,stone,grain = grit(.72,520),grit(6.5,50),grit(82,-420)
    clouds = mix(washes,stone,.35,-1610,400)
    pits = mix(clouds,grain,.52,-1390,130)
    gravel = tint(pits,(.005,.004,.003),(.086,.072,.054),.391,.61,-1140,380)
    fine = tint(grain,(.14,.12,.10),(.95,.91,.78),.24,.57,-1140,60)
    albedo = mix(gravel,fine,.61,-830,360,'MULTIPLY')
    margin = node('Attribute',-830,130)
    margin.attribute_name = 'Roadside'
    edge = mix(albedo,(.34,.27,.18,1),margin.outputs['Fac'],-590,380,'MULTIPLY')
    plug(bsdf.inputs['Base Color'],edge)
    plug(bsdf.inputs['Roughness'],tint(clouds,(.20,)*3,(.74,)*3,.39,.54,-600,-120))
    damp = tint(washes,(.04,)*3,(.48,)*3,.435,.55,-1080,-320)
    bump = node('Bump',-358,-495)
    plug(bump.inputs['Strength'],damp)
    plug(bump.inputs['Distance'],.017)
    plug(bump.inputs['Height'],mix(stone,grain,.78,-1250,-700))
    plug(bsdf.inputs['Normal'],bump.outputs[0])
    for name in (road.ROAD,road.DECK):
        obj = town.objects[name]
        if obj.data.users>1:
            obj.data = obj.data.copy()
        assert len(obj.data.materials)==1
        obj.data.materials[0] = mat



def tie_in(town):
    # The bevelled road of the earlier street continues under the fan.
    # Raise its last courses gradually through the join. The meeting line
    # now follows the staggered joints rather than one transverse step.
    rng = np.random.default_rng(173)
    for index in range(21,27):
        obj = town.objects[f'Pavage • Grès.{index:03}']
        p = _coords(obj)
        q = p.copy()
        for group in _islands(obj.data):
            cx,cy,cz = p[group].mean(0)
            if cx<-10.5 or cy>north(cx):
                continue
            x,y,z = p[group].T
            decay = road.smooth((-5.38-cx+.31*np.sin(2.84*cy)+rng.uniform(-.28,.28))/1.18)
            w = road.smooth((x+10.35)/2.51)
            q[group,2] += w*decay*(.029+rng.uniform(-.0025,.0025))
        _write(obj,p,q)
    # The first marker of the next, narrower walk straddled the apron.
    # Keep its base within the first course on the canal side of the join.
    post = town.objects['Pont • mobilier des rives | roc']
    p = _coords(post)
    q = p.copy()
    group, = [g for g in _islands(post.data) if p[g,0].min()<END]
    q[group,0] += .067
    _write(post,p,q)

    # Keep the grass tuft at the first post on the planted side.
    for name in ('aiguilles','mousse','ifPont','écorce'):
        obj = town.objects['Pont • mobilier des rives | '+name]
        p = _coords(obj)
        q = p.copy()
        for ids in _islands(obj.data):
            x,y,z = p[ids].T
            if (x.min()<END and x.max()>.48 and y.min()<-3.18 and y.max()>-4.45
                    and z.max()<.68 and z.max()>.20):
                q[ids,0] += END+.08-x.min()
                q[ids,1] += -3.22-y.min()
        if not np.array_equal(q,p):
            _write(obj,p,q)


def footway(tree,owners):
    count = 0
    for x in np.linspace(START+.002,END-.002,301):
        for d in np.linspace(.007,1.207,61):
            y = north(x)+d
            hit,_,index,_ = tree.ray_cast((x,y,2),(0,0,-1),2.3)
            assert hit is not None,(x,y)
            assert -.05<hit.z<.28,(x,y,hit.z,owners[index])
            count += 1
    print('Hotel pavement samples',count)



def drift(town):
    # The old debris lay in identical rows across the changed camber.
    # Keep whole pieces and seat each one on the top of the new surface.
    rng = np.random.default_rng(61)
    obj = town.objects[road.ROAD]
    bed = BVHTree.FromPolygons(_coords(obj),_faces(obj),all_triangles=True)
    count = 0
    for obj in sorted(town.objects,key=lambda o:o.name):
        if (not obj.name.startswith(('Pont • terre humide | ','Pont • mobilier des rives | '))
                or obj.name in (junction.RIM,junction.PAVEMENT,road.FLAGS) or obj.hide_render):
            continue
        p = _coords(obj)
        q = p.copy()
        for group in _islands(obj.data):
            if len(group)>24:
                continue
            r = p[group]
            if r[:,2].max()>.095 or r[:,2].min()<-.023:
                continue
            x,y,z = r.mean(0)
            if x<-4.2 or x>9.72:
                continue
            side = 1 if y> -8.0 else -1
            edge = north if side>0 else road.south
            if not -.09 < side*(edge(x)-y)<.62:
                continue
            span = np.ptp(r[:,:2],axis=0).max()
            if span>.6:
                continue
            xx = np.clip(x+rng.normal(0,.32),-4.35,9.36)
            width = .24+.13*np.sin(xx*2.7+side)+.08*np.sin(xx*5.8)
            yy = edge(xx)-side*(.035+width*min(3.,rng.exponential(.7)))
            hit = bed.ray_cast((xx,yy,.4),(0,0,-1),.7)[0]
            assert hit
            ang = rng.uniform(-np.pi,np.pi)
            c,s = np.cos(ang),np.sin(ang)
            factor = min(1.,.13/max(.001,span))*rng.uniform(.64,1.09)
            q[group,:2] = (r[:,:2]-(x,y))@np.array([[c,s],[-s,c]])*factor+(xx,yy)
            q[group,2] = (r[:,2]-r[:,2].min())*.59+hit.z+rng.uniform(-.0007,.0018)
            count += 1
        if not np.array_equal(p,q):
            _write(obj,p,q)
    print('Rebedded gutter pieces',count)


def verify(town):
    assert town[FLAG] == 'CXXVII'
    widths = np.array([north(x)-road.south(x) for x in np.linspace(START,9.59,1001)])
    assert np.all(np.diff(widths)<=1e-6)
    assert 8.70 < north(-4)-road.south(-4) < 8.73
    block = town.objects[junction.RIM]
    p = _coords(block)
    curb = BVHTree.FromPolygons(p,_faces(block),all_triangles=True)
    distances = []
    for x in np.linspace(START+.013,END-.013,551):
        y = north(x)
        hit = curb.ray_cast((x,y+.055,1),(0,0,-1),1.1)[0]
        if hit:
            distances.append(hit.z)
    print('Hotel curb contacts',len(distances),'widths',
          [round(north(x)-road.south(x),3) for x in (START,-4,0,END,2.5,6,9.3)])
    assert len(distances)>500
    return set()


def build(town):
    assert town.get('roof_profile') and not town.get(FLAG)
    fit(town)
    taper(town)
    tie_in(town)
    drift(town)
    rain(town)
    town[FLAG] = 'CXXVII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXVII')
