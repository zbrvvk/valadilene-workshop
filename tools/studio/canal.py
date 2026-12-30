"""Surface study for the canal and station in PC views 101 and 072.

Only shaders on existing materials are edited in this study.
"""
import bpy


def finish(label, stretch, palette, amplitude, grain, roughness, metal=0.0):
    mat = bpy.data.materials[label]
    assert mat.users > 0
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, x, y):
        n = tree.nodes.new('ShaderNode' + kind)
        n.location = x, y
        return n

    def link(a, output, b, input):
        tree.links.new(a.outputs[output], b.inputs[input])

    # Metre coordinates stay continuous across the bevels and the end faces.
    coords = node('NewGeometry', -1150, 100)
    scale = node('VectorMath', -940, 100)
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = stretch
    link(coords, 'Position', scale, 0)
    def noise(upstream, size, detail, distortion, y):
        n = node('TexNoise', -700, y)
        n.inputs['Scale'].default_value = size
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = 0.67
        n.inputs['Distortion'].default_value = distortion
        link(upstream, 0, n, 'Vector')
        return n

    broad = noise(coords, 2.8, 6, 0.3, 500)
    fine = noise(scale, 1, 5, 0.18, 50)
    pits = noise(coords, grain, 3.5, 0.05, -390)
    shade = node('MixRGB', -405, 400)
    shade.inputs[0].default_value = 0.61
    link(broad, 'Fac', shade, 1)
    link(fine, 'Fac', shade, 2)
    ramp = node('ValToRGB', -160, 405)
    link(shade, 0, ramp, 0)
    ends = ramp.color_ramp.elements
    ends[0].position, ends[1].position = 0.31, 0.69
    stops = [ends[0], ends.new(0.43), ends.new(0.57), ends[-1]]
    for stop, rgb in zip(stops, palette):
        stop.color = (*rgb, 1)
    relief = node('MixRGB', -410, -40)
    relief.inputs[0].default_value = 0.34
    link(fine, 'Fac', relief, 1)
    link(pits, 'Fac', relief, 2)
    bump = node('Bump', -90, -110)
    link(relief, 0, bump, 'Height')
    bump.inputs['Strength'].default_value = 0.63
    bump.inputs['Distance'].default_value = amplitude
    p = node('BsdfPrincipled', 190, 315)
    link(ramp, 0, p, 'Base Color')
    link(bump, 'Normal', p, 'Normal')
    p.inputs['Roughness'].default_value = roughness
    p.inputs['Metallic'].default_value = metal
    link(p, 0, node('OutputMaterial', 520, 300), 'Surface')
    print('FINISH', mat.name, mat.users)



rock = [(0.01,0.008,0.007),(0.039,0.032,0.033),(0.118,0.103,0.091),(0.235,0.222,0.214)]
bank = [(0.012,0.013,0.01),(0.053,0.044,0.039),(0.131,0.103,0.079),(0.248,0.24,0.215)]
moss = [(0.009,0.008,0.007),(0.030,0.035,0.018),(0.09,0.09,0.036),(0.17,0.175,0.093)]
stone = [(0.018,0.014,0.013),(0.082,0.078,0.067),(0.20,0.192,0.18),(0.34,0.32,0.28)]
iron = [(0.005,0.005,0.005),(0.015,0.012,0.013),(0.058,0.032,0.025),(0.132,0.073,0.040)]
turf = [(0.008,0.009,0.005),(0.033,0.036,0.015),(0.085,0.079,0.041),(0.180,0.145,0.086)]

def canal():
    def apply(label, *args):
        finish('viaduc • ' + label, *args)
    apply('120 roc', (7,9,13), rock, 0.043, 63, 0.74)
    apply('121 mousse', (6,7,5), moss, 0.039, 46, 0.82)
    apply('130 rivePont', (12,11,16), bank, 0.028, 65, 0.76)
    apply('131 voiePont', (15,14,19), stone, 0.018, 107, 0.65)
    apply('132 bordPont', (8,10,9), stone, 0.022, 93, 0.69)
    apply('137 schistePont', (10,9,17), stone, 0.026, 93, 0.61)
    apply('140 pavéPont', (19,17,18), rock, 0.012, 129, 0.56)
    apply('134 ferrurePont', (14,14,20), iron, 0.008, 116, 0.48, 0.59)
    apply('126 fonte', (17,15,12), iron, 0.007, 115, 0.45, 0.59)
    water=bpy.data.materials['viaduc • 129 lac']
    mat=next(n for n in water.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    print('WATER', [(i.name,i.is_linked) for i in mat.inputs if i.is_linked])
    for key, value in [('Base Color',(0.026,0.024,0.022,1)),('Roughness',0.065),('IOR',1.334),('Metallic',0.14)]:
        socket=mat.inputs[key]
        for link in list(socket.links):
            water.node_tree.links.remove(link)
        socket.default_value=value
    for bump in water.node_tree.nodes:
        if bump.type=='BUMP':
            bump.inputs['Strength'].default_value=0.25
            bump.inputs['Distance'].default_value=0.004

def station():
    finish('parvis • 132 grassS', (4.4,4.4,1.8), turf, 0.002, 120, 0.73)
    finish('parvis • 128 kerbS', (17,19,17), stone, 0.009, 97, 0.69)
    finish('parvis • 127 roadS', (18,19,16), stone, 0.016, 120, 0.67)
