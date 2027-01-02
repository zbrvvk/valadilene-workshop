"""Continue the street setts into the narrower approach to the bridge.

Keep the canal deck, the hotel forecourt, the old sandstone and the gutter.
Fit a short fan of courses to their actual edges. Road widths are provisional.
"""
import bpy
import math
import random

from kerb import _edit, _stone

SETTS = 'Street · setts at the bridge bend'
RIM = 'Pont • terre humide | bordPont'
PAVEMENT = 'Pont • terre humide | pavéPont'
WEST = -7.73
EAST = -4.0


def limits(x):
    f = min(1, max(0, (x-WEST)/(EAST-WEST)))
    g = min(1, max(0, (x-EAST)/(-1.8915-EAST)))
    return -12.98+2.03*f, -4.18-1.19*f-.376*g


def grade(x, y):
    # The base layers meet at -7.73 and -5.796. Raise the tops gently
    # ahead of the second step, then let them recede into the wet deck.
    return (-.014 + .023*min(1, max(0, (x+6.96)/1.155))
            - .011*min(1, max(0, (x+2.35+.17*math.cos(3*y))/2.95)))


def paving():
    source = bpy.data.objects['Pavage • Grès.025']
    rng = random.Random(173)
    vertices, faces, indices = [], [], []

    def section(x, y):
        lo, hi = limits(x)
        return min(hi-.003, max(lo+.003, y))

    def stone(left, right, low, high):
        p = [(left, section(left, low)), (right, section(right, low)),
             (right, section(right, high)), (left, section(left, high))]
        if min(p[2][1]-p[1][1], p[3][1]-p[0][1]) < .045:
            return
        first = len(vertices)
        material = rng.randrange(len(source.data.materials))
        dh = rng.uniform(-.0024, .0024)
        for ring in range(3):
            for i,(x,y) in enumerate(p):
                inset = .005 if ring == 2 else 0.
                x += inset if i in (0,3) else -inset
                y += inset if i in (0,1) else -inset
                z = -.045 if ring == 0 else grade(x, y)+dh-(.005 if ring==1 else 0)
                vertices.append((x,y,z))
        faces.append(tuple(first+i for i in (3,2,1,0)))
        for k in (first, first+4):
            for i in range(4):
                a,b = k+i, k+(i+1)%4
                faces.append((a,b,b+4,a+4))
        faces.append(tuple(first+i for i in range(8,12)))
        indices.extend([material]*10)

    for row in range(52):
        y = -12.98+row*8.80/52
        x = WEST
        pitch = .313 if row%2 else .155
        while x < .55:
            end = x+pitch+rng.uniform(-.014, .014)
            stone(x+.006, end-.006, y+.005, y+8.80/52-.005)
            x = end
            pitch = .313
    data = bpy.data.meshes.new(SETTS)
    data.from_pydata(vertices, [], faces)
    for mat in source.data.materials:
        data.materials.append(mat)
    for face,index in zip(data.polygons, indices, strict=True):
        face.material_index = index
    data.update()
    obj = bpy.data.objects.new(SETTS, data)
    obj.color = source.color
    for collection in source.users_collection:
        collection.objects.link(obj)


def northern_walk():
    # The last old course is 772 mm wide. Meet it without restacking
    # the existing flags further east. The lip meets the original hotel apron.
    objects = bpy.context.scene.objects
    with _edit(objects[PAVEMENT]) as solid:
        for j in range(7):
            for i in range(3):
                x0 = WEST+(EAST-WEST)*j/7+.004
                x1 = WEST+(EAST-WEST)*(j+1)/7-.004
                def course(x, t):
                    lo = limits(x)[1]+.115
                    return lo + (-3.764-lo)*t
                xy = [(x0,course(x0,i/3)+.004), (x1,course(x1,i/3)+.004),
                      (x1,course(x1,(i+1)/3)-.004), (x0,course(x0,(i+1)/3)-.004)]
                _stone(solid, xy, -.049, .015+.097*j/6, .004)
        for j in range(4):
            x0 = EAST+(-1.8915-EAST)*j/4+.004
            x1 = EAST+(-1.8915-EAST)*(j+1)/4-.004
            for i in range(2):
                a = -4.475+.356*i
                _stone(solid, [(x0,a), (x1,a), (x1,a+.348), (x0,a+.348)], -.049, .112+.012*j, .004)
            if j:
                xy = [(x0,limits(x0)[1]+.115), (x1,limits(x1)[1]+.115), (x1,-5.262), (x0,-5.262)]
                _stone(solid, xy, -.049, .112, .003)
    with _edit(objects[RIM]) as solid:
        for start,stop,count,z0,z1 in ((WEST,EAST,7,.02,.13),(EAST,-1.8915,4,.13,.206)):
            for j in range(count):
                a = start+(stop-start)*j/count+.004
                b = start+(stop-start)*(j+1)/count-.004
                ya,yb = limits(a)[1],limits(b)[1]
                _stone(solid, [(a,ya), (b,yb), (b,yb+.111), (a,ya+.111)],
                       -.048, z0+(z1-z0)*j/(count-1), .004)


def check():
    obj = bpy.context.scene.objects[SETTS]
    assert obj.visible_get() and not obj.hide_render and obj.visible_camera
    mesh = obj.data
    assert len(mesh.vertices)%12 == 0
    count = len(mesh.vertices)//12
    assert 900 < count < 1450 and len(mesh.polygons) == count*10
    assert all(f.normal.z > .98 for f in list(mesh.polygons)[9::10])
    revised = bpy.context.scene.get('hotel_bend')
    if revised:
        import hotel_bend
    for v in mesh.vertices:
        x,y,z = v.co
        a,b = limits(x)
        cap = .012
        if revised:
            a,b = hotel_bend.road.south(x),hotel_bend.north(x)
            cap = .056
        assert a-.002 < y < b+.002 and -.046 <= z <= cap, v.co
    print('Bridge approach, new sandstone setts', count)


def build():
    paving()
    northern_walk()
    bpy.context.view_layer.update()
    check()
    return {PAVEMENT, RIM}
