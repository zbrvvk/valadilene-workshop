"""Material passes for the rear garden in views 183 and 184.

All new shading uses metric coordinates in the town. The maps retain the
original Workbench object colours. None of the source materials are edited.
"""
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_study import street_view

REAR = 'Manoir • façade arrière | '
PATH = 'Manoir • jardin • chemin | '
GARDEN = 'Manoir • jardin • '
LEAF = ('feuillage des haies', 'herbes', 'lierre', 'ramure')
VIEWS = (
    ('Ladder and threshold', (-80.75, -81.57, 1.54), (-78.93, -75.23, .68), 54.),
    ('Garden wall', (-85.58, -79.85, 1.63), (-78.72, -74.86, 1.88), 33.),
)
FLAG = 'rear_garden_finish'


def family(name):
    if name=='Manoir • retours de corniche | pierreM':
        return 'ledge'
    if name.startswith(REAR):
        part = name[len(REAR):]
        if part in ('brique', 'briqueDuParc'):
            return 'brick'
        if part == 'piedDeMur':
            return 'course'
        if part == 'sousToit':
            return 'recess'
        if part in ('socle','dormant','retourLucarne','pierreM','volets'):
            return 'trim'
    if name.startswith(PATH):
        return 'soil' if name.endswith('pelouseArriere') else 'stone'
    if name.startswith(tuple(GARDEN + p + ' | ' for p in LEAF)):
        return 'leaf'
    if name.startswith('183 · Manoir • jardin • bosquets | '):
        return 'leaf'
    if name == '183 · Sapins • vallée.945':
        return 'fir'


# RGB multipliers in scene-linear space, dark and light ends of the wash.
WASH = {
    'soil': ((.025,.06,.042),(.216,.326,.202)),
    'leaf': ((.12,.25,.177),(.51,.74,.52)),
    'stone': ((.134,.184,.172),(.57,.65,.6)),
    'brick': ((.28,.33,.23),(.72,.76,.59)),
    'course': ((.235,.35,.23),(.83,.97,.68)),
    'ledge': ((.09,.117,.085),(.26,.275,.20)),
    'trim': ((.24,.245,.21),(.69,.68,.59)),
    'recess': ((.024,.03,.04),(.068,.076,.09)),
    'fir': ((.39,.56,.58),(.83,.96,.98)),
}


def finish(material, kind):
    tree = material.node_tree
    shader, = (n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    base = shader.inputs['Base Color']
    source = base.links[0].from_socket if base.is_linked else None
    link = tree.links.new

    def node(key, label, x, y):
        item = tree.nodes.new('ShaderNode'+key)
        item.label = item.name = label
        item.location = (shader.location.x+x, shader.location.y+y)
        return item

    def product(a, b, name, x, y):
        mix = node('MixRGB', name, x, y)
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1
        link(a, mix.inputs[1])
        link(b, mix.inputs[2])
        return mix.outputs[0]

    pos = node('NewGeometry', 'Town coordinates', -1770, 940).outputs['Position']
    noise = node('TexNoise', 'Rain stains', -1490, 930)
    link(pos, noise.inputs['Vector'])
    noise.inputs['Scale'].default_value = .93 if kind!='stone' else 3.6
    noise.inputs['Detail'].default_value = 7
    noise.inputs['Roughness'].default_value = .72
    dye = node('ValToRGB', 'Moss and oxide', -1230, 930)
    for stop, val, colour in zip(dye.color_ramp.elements, (.36,.64), WASH[kind]):
        stop.position = val
        stop.color = (*colour, 1)
    link(noise.outputs['Fac'], dye.inputs['Fac'])
    wash = dye.outputs['Color']
    if kind in ('brick','course'):
        # Project on both wall directions without changing the window UVs.
        projection = node('VectorMath', 'Brick courses in metres', -1500, 1570)
        projection.operation = 'DOT_PRODUCT'
        projection.inputs[1].default_value = (1.,1.,0.)
        link(pos, projection.inputs[0])
        height = node('SeparateXYZ', 'Height', -1500, 1260)
        link(pos, height.inputs[0])
        coord = node('CombineXYZ', 'Horizontal run and elevation', -1260, 1420)
        link(projection.outputs['Value'], coord.inputs['X'])
        link(height.outputs['Z'], coord.inputs['Y'])
        if kind == 'brick':
            tile = node('TexBrick', 'Stretcher bond', -1030, 1550)
            link(coord.outputs[0], tile.inputs['Vector'])
            for label, value in [('Scale',1.), ('Mortar Size', .005), ('Mortar Smooth',.65),
                                 ('Brick Width',.235), ('Row Height',.085),
                                 ('Color1',(.86,.81,.69,1)), ('Color2',(.58,.60,.47,1)),
                                 ('Mortar',(.26,.29,.23,1))]:
                tile.inputs[label].default_value = value
            wash = product(wash, tile.outputs['Color'], 'Garden brick', -725, 1060)
            bump = node('Bump', 'Recessed joints', -430, 1390)
            bump.invert = True
            bump.inputs['Strength'].default_value = .58
            bump.inputs['Distance'].default_value = .005
            link(tile.outputs['Fac'], bump.inputs['Height'])
            normal = shader.inputs['Normal']
            if normal.is_linked:
                link(normal.links[0].from_socket, bump.inputs['Normal'])
            link(bump.outputs['Normal'], normal)
        else:
            wet = node('MapRange', 'Damp at the base', -880, 1420)
            wet.clamp = True
            for index, value in enumerate((.05,1.65,.24,1.),1):
                wet.inputs[index].default_value = value
            link(height.outputs['Z'], wet.inputs[0])
            wash = product(wash, wet.outputs[0], 'Waterline', -630, 1070)
    mix = node('MixRGB', 'Garden finish', -290, 865)
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.
    if source:
        link(source, mix.inputs[1])
    else:
        mix.inputs[1].default_value = base.default_value
    link(wash, mix.inputs[2])
    link(mix.outputs[0], base)
    if kind in ('stone','soil','course','recess'):
        rough = shader.inputs['Roughness']
        for edge in list(rough.links):
            tree.links.remove(edge)
        rough.default_value = .63 if kind=='stone' else .78
        shader.inputs['Specular IOR Level'].default_value = .26


def shade(town):
    copies = {}
    for obj in sorted(town.objects, key=lambda o:o.name):
        kind = family(obj.name)
        if not kind:
            continue
        if obj.data.users>1:
            obj.data = obj.data.copy()
        for index, mat in enumerate(list(obj.data.materials)):
            key = (kind, mat.name)
            if key not in copies:
                new = mat.copy()
                new.name = 'Garden / '+kind+' / '+mat.name
                finish(new, kind)
                copies[key] = new
            obj.data.materials[index] = copies[key]
    print('Garden finishes',len(copies),flush=True)


def build(town):
    assert town.get('estate_overviews')=='CVIII' and FLAG not in town
    shade(town)
    import hedgerow
    hedgerow.build(town)
    fill = town.objects['183 · Свет на листве']
    fill.data = fill.data.copy()
    fill.data.energy = 65.
    from mathutils import Vector
    lamp = town.objects['184 · Сад у стены']
    lamp.data = bpy.data.lights.new('Garden / ladder light', 'SPOT')
    lamp.location = (-76.30,-80.5,5.1)
    lamp.rotation_euler = (Vector((-79.62,-73.6,1.96))-lamp.location).to_track_quat('-Z','Y').to_euler()
    lamp.data.spot_size = 1.06
    lamp.data.spot_blend = .88
    lamp.data.shadow_soft_size = .12
    lamp.data.energy = 3100.
    lamp.data.volume_factor = .025
    lamp.data.color = (.88,.965,1.)
    for view in VIEWS:
        street_view(view)
    town[FLAG] = 'CIX'
    bpy.context.view_layer.update()


def verify(town):
    import hedgerow
    assert town[FLAG]=='CIX'
    hedgerow.verify(town)
    touched = [o for o in town.objects if family(o.name)]
    for o in touched:
        for material in o.data.materials:
            assert material.name.startswith('Garden / '+family(o.name)+' / ')
            assert material.node_tree.nodes['Garden finish'].outputs[0].is_linked
    for other in town.objects:
        if other.type=='MESH' and not family(other.name) and other.name!=hedgerow.GROWTH:
            assert all(not m or not m.name.startswith('Garden / ') for m in other.data.materials)
    print('Garden materials isolated on',len(touched),'original objects')


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    verify(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CIX')
