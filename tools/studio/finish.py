"""Surface study for the dam in the 2002 PC views 109 and 110.

Only shaders on the existing dam materials are edited in this study.
"""
import bpy


def finish(label, stretch, palette, amplitude, grain, roughness, metal=0.0):
    mat = bpy.data.materials['ecluse • ' + label]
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
    shade.inputs[0].default_value = 0.72
    link(broad, 'Fac', shade, 1)
    link(fine, 'Fac', shade, 2)
    ramp = node('ValToRGB', -160, 405)
    link(shade, 0, ramp, 0)
    ends = ramp.color_ramp.elements
    ends[0].position, ends[1].position = 0.27, 0.73
    stops = [ends[0], ends.new(0.43), ends.new(0.60), ends[-1]]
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


wood = [(0.007,0.008,0.010), (0.020,0.016,0.020), (0.064,0.055,0.060), (0.148,0.130,0.123)]
schist = [(0.030,0.026,0.022), (0.075,0.066,0.058), (0.165,0.153,0.133), (0.295,0.286,0.261)]
moss = [(0.013,0.012,0.011), (0.046,0.044,0.030), (0.106,0.117,0.068), (0.18,0.19,0.115)]
rock = [(0.018,0.016,0.015), (0.051,0.043,0.041), (0.104,0.095,0.089), (0.262,0.256,0.24)]
iron = [(0.017,0.014,0.013), (0.055,0.031,0.018), (0.125,0.065,0.030), (0.225,0.193,0.155)]
finish('133 ecluseEc', (46,34,2.1), wood, 0.017, 150, 0.72)
finish('134 madrierEc', (20,13,16), wood, 0.009, 168, 0.5)
finish('132 pierreEc', (11,14,13), schist, 0.043, 88, 0.68)
finish('136 schisteEc', (6,9,10), schist, 0.035, 90, 0.6)
finish('137 mousseEc', (3,5,4), moss, 0.064, 80, 0.88)
finish('121 mousse', (5,8,7), moss, 0.062, 67, 0.89)
finish('120 roc', (4,5,8), rock, 0.060, 94, 0.65)
finish('131 acierEc', (8,9,6), iron, 0.027, 80, 0.46, 0.65)


"""Make reference-camera proofs from the reopened v84.1 scene."""
import bpy, sys, os, traceback, subprocess
from pathlib import Path
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
mode, side, quality, *views = sys.argv[sys.argv.index('--')+1:]
s=next(x for x in bpy.data.scenes if x.name.startswith("04 " if "179" in views else "01 "))
bpy.context.window.scene=s
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
s.render.resolution_percentage=100
s.render.resolution_x=int(side)
s.render.resolution_y=int(side)*3//4
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=94
s.render.use_border=False
s.render.use_persistent_data=True
s.cycles.samples=int(quality)
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.device='CPU'
s.cycles.max_bounces=5
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=3
s.cycles.volume_bounces=2
s.cycles.sample_clamp_indirect=5
if mode=='cycles':
    s.cycles.transparent_max_bounces=12
    s.cycles.adaptive_min_samples=min(int(quality),8)
    for k in views:
        s.camera=cams[k]
        s.render.filepath=str(out/(mode+k+'.jpg'))
        print('PROOF',k,s.name,flush=True)
        bpy.ops.render.render(write_still=True,scene=s.name)
else:
    def capture():
        subprocess.run(['import','-window','root',str(out/'startup.png')],check=True)
        bpy.ops.wm.quit_blender()
    bpy.app.timers.register(capture,first_interval=10)
