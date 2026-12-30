"""Render a single workshop still from v84.2, without saving changes to the model."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import shutil
import tempfile

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
RECIPES = json.loads((HERE / 'stills.json').read_text(encoding='utf8'))


def lamp(obj):
    material = obj.data.materials[0].copy()
    tree = material.node_tree
    output = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL')
    shader = tree.nodes.new('ShaderNodeEmission')
    shader.inputs[0].default_value = (1, 0.70, 0.38, 1)
    shader.inputs[1].default_value = 4.8
    tree.links.new(shader.outputs[0], output.inputs[0])
    obj.material_slots[0].link = 'OBJECT'
    obj.material_slots[0].material = material


def adjust(tree, socket, operation, value):
    if socket.is_linked:
        original = socket.links[0].from_socket
        node = tree.nodes.new('ShaderNodeMath')
        node.operation = operation
        node.inputs[1].default_value = value
        tree.links.new(original, node.inputs[0])
        tree.links.new(node.outputs[0], socket)
    elif operation == 'MULTIPLY':
        socket.default_value *= value


def wet_stone(tree):
    shader = next(n for n in tree.nodes if n.type == 'BSDF_PRINCIPLED')
    coord = tree.nodes.new('ShaderNodeNewGeometry')
    rain = tree.nodes.new('ShaderNodeTexNoise')
    rain.inputs['Scale'].default_value = 0.41
    rain.inputs['Detail'].default_value = 5
    rain.inputs['Distortion'].default_value = 0.20
    tree.links.new(coord.outputs['Position'], rain.inputs[0])
    ramp = tree.nodes.new('ShaderNodeValToRGB')
    for stop, position, grey in zip(ramp.color_ramp.elements, (0.33, 0.69), (0.23, 0.79)):
        stop.position = position
        stop.color = (grey, grey, grey, 1)
    tree.links.new(rain.outputs[0], ramp.inputs[0])
    tree.links.new(ramp.outputs[0], shader.inputs['Roughness'])
    shader.inputs['IOR'].default_value = 1.35
    shader.inputs['Specular IOR Level'].default_value = 0.31
    bump = next(n for n in tree.nodes if n.type == 'BUMP')
    bump.inputs['Strength'].default_value = 0.14


def materials(scene, key, recipe):
    glass = ('Réverbères | laitD', 'Virage • pavés | laitD', 'Pont • réverbères | lampePont',
             'Hôtel • lanternes | htLamp', 'Фонарь у булочной · стекло', 'фонарь · стекло')
    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        if any(name in obj.name for name in glass):
            lamp(obj)
        if key == 'bridge' and obj.name == 'Passerelle • rive ouest | vitreV':
            lamp(obj)
        if obj.display_type == 'WIRE':
            for mat in obj.data.materials:
                if mat and mat.node_tree:
                    for n in list(mat.node_tree.nodes):
                        if n.type == 'PRINCIPLED_VOLUME':
                            adjust(mat.node_tree, n.inputs['Density'], 'MULTIPLY', recipe['volume'])
    for mat in bpy.data.materials:
        if mat.name.startswith(('Retour • pavé ', 'street • 4 pave')):
            if key == 'street':
                wet_stone(mat.node_tree)
            else:
                for n in list(mat.node_tree.nodes):
                    if n.type == 'BSDF_PRINCIPLED':
                        adjust(mat.node_tree, n.inputs['Roughness'], 'ADD', 0.135 if key == 'bridge' else 0.14)


def camera(scene, recipe):
    original = next(o for o in scene.objects if o.type == 'CAMERA' and o.name[:3] == recipe['based_on'])
    if 'eye' not in recipe:
        return original
    cam = original.copy()
    cam.data = original.data.copy()
    cam.data.type = 'PERSP'
    cam.data.lens = recipe['lens']
    cam.data.sensor_width = 36
    cam.data.shift_x = cam.data.shift_y = 0
    cam.data.clip_start = 0.1
    cam.data.dof.use_dof = False
    cam.location = recipe['eye']
    cam.rotation_euler = recipe['rotation']
    scene.collection.objects.link(cam)
    return cam


def lights(scene, key, recipe):
    sun = next(o for o in scene.objects if o.type == 'LIGHT' and o.data.type == 'SUN')
    sun.rotation_euler = Vector(recipe['sun']).to_track_quat('-Z', 'Y').to_euler()
    sun.data.energy = recipe['energy']
    sun.data.angle = recipe['angle']
    sun.data.color = recipe['light']
    bg = scene.world.node_tree.nodes['Background']
    bg.inputs['Strength'].default_value = recipe['sky']
    if key != 'bridge':
        bg.inputs['Color'].default_value = (0.50, 0.57, 0.68, 1) if key == 'street' else (0.51, 0.58, 0.70, 1)
    scene.view_settings.exposure = recipe['exposure']
    scene.view_settings.look = 'AgX - Medium High Contrast'
    if key == 'hotel':
        for i, loc in enumerate([(-62.25, -0.65, 2.77), (-61.48, 1.9, 1.88)]):
            light = bpy.data.lights.new('Soft reflection', 'AREA')
            light.energy = [62, 31][i]
            light.size = [2.6, 1.05][i]
            light.color = [(1, 0.83, 0.6), (1, 0.78, 0.55)][i]
            obj = bpy.data.objects.new(light.name, light)
            scene.collection.objects.link(obj)
            obj.location = loc
            obj.rotation_euler = (Vector((-61.95, 3.8, 1.75)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def atmosphere(scene, key, recipe):
    scene.render.use_compositing = True
    scene.use_nodes = True
    scene.view_layers[0].use_pass_mist = True
    mist = scene.world.mist_settings
    start, depth, strength, *tint = recipe['veil']
    mist.start, mist.depth = start, depth
    mist.falloff = 'LINEAR' if key == 'bridge' else 'QUADRATIC'
    tree = scene.node_tree
    tree.nodes.clear()
    src = tree.nodes.new('CompositorNodeRLayers')
    src.scene = scene
    factor = tree.nodes.new('CompositorNodeMath')
    factor.operation = 'MULTIPLY'
    factor.inputs[1].default_value = strength
    tree.links.new(src.outputs['Mist'], factor.inputs[0])
    mix = tree.nodes.new('CompositorNodeMixRGB')
    mix.inputs[2].default_value = (*tint, 1)
    tree.links.new(src.outputs['Image'], mix.inputs[1])
    tree.links.new(factor.outputs[0], mix.inputs[0])
    glow = tree.nodes.new('CompositorNodeGlare')
    glow.glare_type = 'FOG_GLOW'
    glow.quality = 'HIGH'
    glow.size = 7
    glow.threshold = 2.2
    glow.mix = -0.67 if key in ('street', 'bridge') else -0.48
    tree.links.new(mix.outputs[0], glow.inputs[0])
    tree.links.new(glow.outputs[0], tree.nodes.new('CompositorNodeComposite').inputs[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('view', choices=RECIPES)
    parser.add_argument('output', type=Path)
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--samples', type=int, default=24)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
    if not (320 <= args.width <= 7680 and args.width % 16 == 0 and 1 <= args.samples <= 1024):
        parser.error('Choose a width divisible by 16 in 320–7680 and a sample count in 1–1024')
    if args.output.suffix != '.jpg' or not args.output.parent.is_dir():
        parser.error('Choose a new .jpg file in an existing folder')
    if args.output.exists() or args.output.is_symlink():
        parser.error('Choose a new filename')
    expected = (HERE.parent / 'v84.2.sha256').read_text().split()[0]
    with Path(bpy.data.filepath).open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            parser.error('Use the unmodified v84.2 download')
    scene = bpy.context.scene
    if not scene.name.startswith('01 '):
        parser.error('Start in scene 01')
    recipe = RECIPES[args.view]
    scene.camera = camera(scene, recipe)
    materials(scene, args.view, recipe)
    lights(scene, args.view, recipe)
    atmosphere(scene, args.view, recipe)
    scene.render.engine = 'CYCLES'
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.width * 3 // 4 if args.view == 'canal' else args.width * 9 // 16
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 94
    scene.render.use_border = False
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    scene.cycles.device = 'CPU'
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 2
    scene.cycles.glossy_bounces = 3
    scene.cycles.volume_bounces = 2
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.sample_clamp_indirect = 5
    scene.cycles.adaptive_min_samples = min(args.samples, 8)
    scene.cycles.adaptive_threshold = 0.018
    # Exclusive creation keeps an existing picture safe, even if a second render finishes first.
    if 'FINISHED' not in bpy.ops.render.render(scene=scene.name):
        raise RuntimeError('Render cancelled')
    with tempfile.TemporaryDirectory() as folder:
        result = Path(folder) / 'still.jpg'
        bpy.data.images['Render Result'].save_render(str(result), scene=scene)
        with result.open('rb') as src, args.output.open('xb') as dst:
            shutil.copyfileobj(src, dst)
    print('WROTE', args.view, args.output, args.output.stat().st_size)


if __name__ == '__main__':
    main()
