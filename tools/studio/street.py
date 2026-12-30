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
s.render.resolution_y=int(side)*9//16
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

from mathutils import Vector
from math import pi
s.cycles.transparent_max_bounces=12
s.cycles.adaptive_min_samples=min(int(quality),8)
s.cycles.adaptive_threshold=0.018
def lantern(obj):
    m=obj.data.materials[0].copy()
    output=next(n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
    shader=m.node_tree.nodes.new('ShaderNodeEmission')
    shader.inputs[0].default_value=(1,0.70,0.38,1)
    shader.inputs[1].default_value=4.8
    m.node_tree.links.new(shader.outputs[0],output.inputs[0])
    obj.material_slots[0].link='OBJECT'
    obj.material_slots[0].material=m
for o in s.objects:
    if 'Grand-Rue • Réverbères | laitD' in o.name or 'Virage • pavés | laitD' in o.name:
        print('GLASS',o.name,sorted(set((round(p.x),round(p.y),round(p.z)) for p in (o.matrix_world@v.co for v in o.data.vertices) if p.z>2.8)))
    if o.type=='MESH' and any(x in o.name for x in ('Réverbères | laitD','Virage • pavés | laitD','Pont • réverbères | lampePont','Hôtel • lanternes | htLamp','Фонарь у булочной · стекло','фонарь · стекло')):
        lantern(o)
sun=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN')
sun.rotation_euler=Vector((-1,0.32,-0.43)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=4.8
sun.data.angle=0.055
sun.data.color=(1,0.77,0.52)
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.74
s.view_settings.exposure=0.45
s.view_settings.look='AgX - Medium High Contrast'
def pose(k,ref,eye,rot,lens,ortho=0):
    c=cams[ref].copy()
    c.data=cams[ref].data.copy()
    c.data.type='ORTHO' if ortho else 'PERSP'
    c.data.lens=lens
    c.data.sensor_width=36
    c.data.shift_x=c.data.shift_y=0
    c.data.clip_start=0.1
    c.data.dof.use_dof=False
    if ortho:
        c.data.ortho_scale=ortho
        c.location=Vector(eye)-Vector(rot).normalized()*190
        c.rotation_euler=Vector(rot).to_track_quat('-Z','Y').to_euler()
    else:
        c.location=eye
        c.rotation_euler=rot
    s.collection.objects.link(c)
    cams[k]=c
pose('801','058',(-47.5,-6.7,1.66),(pi/2+0.039,0,-pi/2+0.064),31.0)
pose('802','058',(-55,-6.7,1.66),(pi/2+0.032,0,-pi/2+0.054),38)
pose('803','058',(-45.4,-5.7,1.69),(pi/2+0.045,0,-pi/2+0.082),27.5)
pose('804','067',(-21.7,23.72,1.65),(pi/2+0.035,0,1.49),29)
pose('805','072',(40.4,29.3,2.4),(pi/2+0.062,0,0.777),42)
pose('806','101',(28.85,4.76,4.3),(1.269,0,-2.61),32)
pose('807','053',(-63.25,-5.1,1.58),(1.667,0,-0.206),32)
pose('811','067',(3,31,2),(-0.67,1,-1.07),50,142)
pose('812','067',(-7,26,3),(-0.43,1,-0.80),50,106)
pose('813','067',(-10,26,4),(-0.73,1,-0.69),50,80)
pose('814','067',(3,26,3),(0.15,1,-1.36),50,160)
s.render.use_compositing=False
for o in s.objects:
    if o.type=='MESH' and o.display_type=='WIRE':
        if 840<=int(views[0])<880:
            o.hide_render=True
        else:
            for m in o.data.materials:
                if not m or not m.node_tree: continue
                nt=m.node_tree
                for n in list(nt.nodes):
                    if n.type=='PRINCIPLED_VOLUME':
                        density=n.inputs['Density']
                        factor=0.40
                        if density.is_linked:
                            src=density.links[0].from_socket
                            scale=nt.nodes.new('ShaderNodeMath')
                            scale.operation='MULTIPLY'
                            scale.inputs[1].default_value=factor
                            nt.links.new(src,scale.inputs[0])
                            nt.links.new(scale.outputs[0],density)
                        else:
                            density.default_value*=factor
if int(views[0])>=840:
    sun.rotation_euler=Vector((0.6,0.82,-0.83)).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=3
    sun.data.angle=0.09
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=1.02
else:
    sun.rotation_euler=Vector((-1,0.43,-0.62)).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=3.5
    sun.data.angle=0.075
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.96
pose('821','058',(-50.3,-6.12,1.53),(pi/2+0.032,0,-pi/2+0.072),30.7)
pose('822','058',(-46.4,-5.27,1.54),(pi/2+0.035,0,-pi/2+0.073),27)
pose('823','058',(-48.3,-5.6,1.58),(pi/2+0.042,0,-pi/2+0.088),32)
pose('824','067',(-20.5,20.75,1.58),(pi/2+0.046,0,1.173),32)
pose('825','072',(44.51,25.44,2.77),(pi/2+0.064,0,0.733),39)
pose('826','101',(28.45,5.25,4.14),(1.282,0,-2.62),28)
pose('827','067',(-20.35,20.55,1.62),(pi/2+0.051,0,1.191),38)
pose('841','067',(3,31,2),(-0.67,1,-1.07),50,142)
pose('842','067',(-7,26,3),(-0.43,1,-0.80),50,106)
pose('843','067',(-10,26,4),(-0.73,1,-0.69),50,80)
pose('844','067',(3,26,3),(0.15,1,-1.36),50,160)
# Angle studies based on the earlier main street and station plates.
pose('831','058',(-50.3,-6.12,1.53),(pi/2+0.032,0,-pi/2+0.072),30.7)
pose('832','058',(-48.3,-5.6,1.58),(pi/2+0.042,0,-pi/2+0.088),32)
pose('833','058',(-49.3,-5.86,1.38),(pi/2+0.066,0,-pi/2+0.078),28.3)
pose('834','072',(44.51,25.44,2.77),(pi/2+0.064,0,0.733),39)
for m in bpy.data.materials:
    if m.name.startswith(('Retour • pavé ', 'street • 4 pave')):
        nt=m.node_tree
        for n in list(nt.nodes):
            if n.type=='BSDF_PRINCIPLED':
                roughness=n.inputs['Roughness']
                if roughness.is_linked:
                    orig=roughness.links[0].from_socket
                    adjust=nt.nodes.new("ShaderNodeMath")
                    adjust.operation='ADD'
                    adjust.inputs[1].default_value=0.14
                    nt.links.new(orig,adjust.inputs[0])
                    nt.links.new(adjust.outputs[0],roughness)
sun.rotation_euler=Vector((-1,0.4,-0.46)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=1.86
sun.data.angle=0.12
sun.data.color=(1,0.77,0.59)
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.81
s.view_settings.exposure=0.21
s.render.use_compositing=True
s.use_nodes=True
s.view_layers[0].use_pass_mist=True
mist=s.world.mist_settings
mist.start=4
mist.depth=97
mist.falloff='LINEAR'
nt=s.node_tree
nt.nodes.clear()
def node(typ):
    return nt.nodes.new('CompositorNode'+typ)
src=node('RLayers')
src.scene=s
factor=node('Math')
factor.operation='MULTIPLY'
factor.inputs[1].default_value=0.61
nt.links.new(src.outputs['Mist'],factor.inputs[0])
mix=node('MixRGB')
mix.inputs[2].default_value=(0.45,0.46,0.528,1)
nt.links.new(src.outputs['Image'],mix.inputs[1])
nt.links.new(factor.outputs[0],mix.inputs[0])
glow=node('Glare')
glow.glare_type='FOG_GLOW'
glow.quality='HIGH'
glow.size=7
glow.threshold=2.2
glow.mix=-0.67
nt.links.new(mix.outputs[0],glow.inputs[0])
nt.links.new(glow.outputs[0],node("Composite").inputs[0])
pose('881','058',(-50.0,-6.20,1.52),(pi/2+0.047,0,-pi/2+0.052),34.2)
pose('882','058',(-48.3,-5.84,1.46),(pi/2+0.042,0,-pi/2+0.062),33.8)
pose('883','058',(-47.5,-5.8,1.35),(pi/2+0.057,0,-pi/2+0.062),30)
pose('884','072',(44.51,25.44,2.77),(pi/2+0.064,0,0.733),39)
mist.start=10
mist.depth=128
mist.falloff='QUADRATIC'
factor.inputs[1].default_value=0.56
mix.inputs[2].default_value=(1.68,1.59,1.50,1)
sun.rotation_euler=Vector((-1,0.25,-0.36)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.12
sun.data.angle=0.042
sun.data.color=(1,0.77,0.48)
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=1.09
s.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.50,0.57,0.68,1)
s.view_settings.exposure=0.13
s.view_settings.look='AgX - Medium High Contrast'
for m in bpy.data.materials:
    if m.name.startswith(('Retour • pavé ', 'street • 4 pave')):
        tree=m.node_tree
        bsdf=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        coord=tree.nodes.new('ShaderNodeNewGeometry')
        rain=tree.nodes.new('ShaderNodeTexNoise')
        rain.inputs['Scale'].default_value=0.41
        rain.inputs['Detail'].default_value=5
        rain.inputs['Distortion'].default_value=0.20
        tree.links.new(coord.outputs['Position'],rain.inputs[0])
        ramp=tree.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=0.33
        ramp.color_ramp.elements[1].position=0.69
        ramp.color_ramp.elements[0].color=(0.23,0.23,0.23,1)
        ramp.color_ramp.elements[1].color=(0.79,0.79,0.79,1)
        tree.links.new(rain.outputs[0],ramp.inputs[0])
        tree.links.new(ramp.outputs[0],bsdf.inputs['Roughness'])
        bsdf.inputs['IOR'].default_value=1.35
        bsdf.inputs['Specular IOR Level'].default_value=0.31
        n=next(n for n in tree.nodes if n.type=='BUMP')
        n.inputs['Strength'].default_value=0.14
pose('885','058',(-48.3,-5.84,1.46),(pi/2+0.042,0,-pi/2+0.062),33.8)
pose('886','058',(-47.5,-5.9,1.35),(pi/2+0.047,0,-pi/2+0.070),30)
pose('887','058',(-48.3,-5.84,1.46),(pi/2+0.042,0,-pi/2+0.062),33.8)
sun.rotation_euler=Vector((-1,0.47,-0.75)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=2.83
sun.data.angle=0.067
mist.start=5
mist.depth=101
factor.inputs[1].default_value=0.64
mix.inputs[2].default_value=(1,1.02,1.06,1)
s.view_settings.exposure=0.24
for k in views:
    if k=='887':
        sun.rotation_euler=Vector((-1,0.31,-0.42)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy=2.3
        mist.depth=105
        factor.inputs[1].default_value=0.54
        mix.inputs[2].default_value=(1.61,1.44,1.20,1)
    s.camera=cams[k]
    s.render.filepath=str(out/(mode+k+'.jpg'))
    print('PROOF',k,s.name,flush=True)
    bpy.ops.render.render(write_still=True,scene=s.name)
