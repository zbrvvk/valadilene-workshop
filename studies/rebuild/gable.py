"""The short wing towards the bridge in the two street views.

This is an exterior study. The gable, raised windows, arch and overhanging
eaves use the existing wing footprint. Sizes and unseen roof slopes are
provisional. Keep the original wall and returns in a hidden collection.
"""
from math import sin, cos, pi
import bmesh
import bpy
from mathutils import Vector

WING = 'Retour • Aile de l’hôtel | '
MASON = 'Hôtel • retour | htStone'
PANEL = 'Street · hotel gable · '
MATERIALS = {
    'stone': WING+'1',
    'zinc': WING+'2',
    'roof': WING+'3',
    'iron': 'Hôtel • mur | htMetal',
    'oak': 'Hôtel • mur | htBois',
    'moulding': 'Hôtel • mur | htEdge',
    'shade': 'Grand-Rue • Maison aux trois baies | creux',
    'light': 'Grand-Rue • Maison aux trois baies | glaceD',
    'sash': 'Grand-Rue • Maison aux trois baies | brunD',
    'brick': 'Grand-Rue • Maison aux trois baies | chamois',
}


def lower(reserve):
    """Keep the rear roof and the hotel windows on the west return."""
    counts = {WING+'0': 72, WING+'2': 384, WING+'3': 52, MASON: 8}
    for key, count in counts.items():
        obj = bpy.data.objects[key]
        old = obj.copy()
        old.name = 'Before gable · '+key
        reserve.objects.link(old)
        obj.data = obj.data.copy()
        data = obj.data
        assert not obj.modifiers and len(data.vertices) == count, key
        mat = obj.matrix_basis
        inv = mat.inverted()
        if key in (MASON, WING+'0'):
            for vertex in list(data.vertices)[:24]:
                p = mat @ vertex.co
                if p.z > 8.9:
                    p.z = 6.362
                    vertex.co = inv @ p
        else:
            # Mesh 3 has a front cap, rear hip and front hip. Mesh 2 is
            # a run of self-contained flashing profiles, six quads each.
            bm = bmesh.new()
            bm.from_mesh(data)
            if key == WING+'3':
                remove = [v for i,v in enumerate(bm.verts) if i < 24 or i >= 38]
            else:
                remove = [v for i,v in enumerate(bm.verts) if 48 <= i < 96 or i >= 264]
            bmesh.ops.delete(bm, geom=remove, context='VERTS')
            bm.to_mesh(data)
            bm.free()
        data.update()
    return set(counts)


def surface(z):
    t = min(1., max(0., (z-2.20)/3.35))
    return -2.698 - .672*t*t*(3-2*t)


def front():
    parts = {material:([],[]) for material in MATERIALS}

    def solid(material, loops):
        points, faces = parts[material]
        base = len(points)
        step = len(loops[0])
        for ring in loops:
            assert len(ring) == step
            points.extend(ring)
        faces.append(tuple(range(base, base+step))[::-1])
        for j in range(len(loops)-1):
            for i in range(step):
                a = base+j*step+i
                b = base+j*step+(i+1)%step
                faces.append((a,b,b+step,a+step))
        cap = base+step*(len(loops)-1)
        faces.append(tuple(range(cap,cap+step)))

    def strip(material, outline, a, b):
        solid(material, [[(x,y,z) for x,z in outline] for y in (a,b)])

    def frame(material, x, w, a, b, inset, depth):
        # Follow the bow of the wall without cutting through a window.
        n = max(1, int((b-a)*10))
        solid(material, [[(x+s*w/2, surface(z)-inset+d, z) for s,d in
                          ((-1,0),(1,0),(1,depth),(-1,depth))]
                         for z in (a+(b-a)*i/n for i in range(n+1))])

    def roundel(material, x, z, radius, a, b):
        strip(material, [(x+radius*cos(i*pi/12), z+radius*sin(i*pi/12))
                         for i in range(24)], a, b)

    # A shallow brick return over the existing stone core.
    levels = [.145, .73, 2.2] + [2.2+3.35*i/30 for i in range(1,31)] + [6.37]
    solid('brick', [[(-1.71,surface(z),z),(1.68,surface(z),z),
                     (1.68,-2.47,z),(-1.71,-2.47,z)] for z in levels])
    for x in (-1.646,1.616):
        frame('stone',x,.143,.154,6.39,.038,.072)
    for x in (-1.07,1.04):
        frame('stone',x,1.17,.15,.239,.038,.072)
    # Recessed arched door seen below the two upper lights.
    arch = [(.433*cos(i*pi/24),1.815+.433*sin(i*pi/24)) for i in range(25)]
    strip('shade', [(-.433,.156),(.433,.156),*arch],-2.746,-2.68)
    for i in range(10):
        x0=-.396+i*.0792
        x1=x0+.076
        z=lambda x:1.815+(.396**2-x*x)**.5
        strip('oak',[(x0,.166),(x1,.166),(x1,z(x1)),(x0,z(x0))],-2.757,-2.714)
    for side in (-1,1):
        frame('moulding',side*.485,.111,.15,1.816,.098,.128)
    for j in range(15):
        a,b = j*pi/15+.003, (j+1)*pi/15-.003
        strip('moulding',[(r*cos(t),1.815+r*sin(t)) for r,t in
                          ((.432,a),(.546,a),(.546,b),(.432,b))],-2.802,-2.69)
    roundel('iron',.27,1.07,.044,-2.794,-2.733)
    # Small divided lights, lintels, projecting lower ledges.
    for x in (-.71,.68):
        frame('shade',x,.687,3.11,4.46,.038,.06)
        frame('light',x,.535,3.20,4.35,.055,.043)
        for u in (-.29,.29):
            frame('sash',x+u,.062,3.14,4.41,.092,.09)
        frame('sash',x,.028,3.18,4.38,.087,.048)
        for z,w in ((3.16,.066),(3.74,.035),(4.03,.04),(4.38,.065)):
            frame('sash',x,.61,z-w/2,z+w/2,.10,.075)
        frame('stone',x,.80,3.069,3.143,.184,.221)
        frame('stone',x,.772,4.421,4.514,.114,.138)
    # Gable and two dark attic vents.
    strip('brick',[(-1.982,6.318),(1.952,6.318),(-.015,8.265)],-3.37,6.99)
    frame('moulding',-.015,3.53,6.320,6.389,.038,.07)
    for x in (-.52,.49):
        roundel('shade',x,6.95,.156,-3.386,-3.32)
        for i in (-1,0,1):
            a=i*.069
            half=(.153**2-a*a)**.5
            strip('zinc',[(x-half,6.94+a),(x+half,6.94+a),
                          (x+half,6.96+a),(x-half,6.96+a)],-3.393,-3.375)
    for side in (-1,1):
        def slope(t):
            return (-.015 + 1.999*side*t,8.218-1.931*t)
        left,right = slope(0), slope(1)
        outline = [left,right,(right[0],right[1]+.126),(left[0],left[1]+.126)]
        strip('roof',outline,-3.596,7.11)
        strip('zinc',outline,-3.656,-3.585)
        for j in range(1,11):
            t=j/11
            a,b=slope(t),slope(t+.011)
            strip('zinc',[(a[0],a[1]+.115),(b[0],b[1]+.115),
                          (b[0],b[1]+.147),(a[0],a[1]+.147)],-3.60,6.998)
        x=right[0]-.044*side
        strip('iron',[(x-.044,6.235),(x+.044,6.235),(x+.044,6.366),
                      (x-.044,6.366)],-3.63,7.)
    strip('zinc',[(-.105,8.30),(.075,8.30),(.045,8.40),(-.075,8.40)],-3.72,7.)
    frame('iron',-.015,.077,8.378,8.67,.236,.112)
    anchor=bpy.data.objects[WING+'0']
    for material,(points,faces) in parts.items():
        name = PANEL+material
        data = bpy.data.meshes.new(name)
        data.from_pydata(points,[],faces)
        bm = bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges)
        bm.to_mesh(data)
        bm.free()
        data.update()
        donor = bpy.data.objects[MATERIALS[material]]
        data.materials.append(donor.data.materials[0])
        item = bpy.data.objects.new(name,data)
        item.color = donor.color
        for collection in anchor.users_collection:
            collection.objects.link(item)
        mod = item.modifiers.new('Worn edges','BEVEL')
        mod.width = .0035
        mod.segments = 2
        mod.harden_normals = True


def check():
    objs = bpy.context.scene.objects
    for k in MATERIALS:
        mesh=objs[PANEL+k].data
        assert mesh.polygons and all(p.area > 1e-8 for p in mesh.polygons)
    assert abs(max(v.co.z for v in objs[PANEL+'roof'].data.vertices)-8.344)<.001
    paved = objs['Pont • terre humide | pavéPont']
    inv=paved.matrix_world.inverted()
    for x in (-.30,0.,.30):
        hit,p,*_ = paved.ray_cast(inv @ Vector((x,-2.79,.48)), inv.to_3x3() @ Vector((0,0,-1)))
        assert hit and abs((paved.matrix_world @ p).z-.162)<.003, x
    print('Hotel gable above the existing paving, three threshold samples')


def build(reserve):
    changed = lower(reserve)
    front()
    bpy.context.view_layer.update()
    check()
    return changed
