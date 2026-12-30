"""Make reference-camera proofs from the reopened v84.2 scene."""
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
                        factor=0.75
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
# Perspectives of the earlier render studies, made in the linked town.
if int(views[0]) in (904,905,906):
    for i,loc in enumerate([(-62.25,-0.65,2.77),(-61.48,1.9,1.88)]):
        light=bpy.data.lights.new('Soft reflection','AREA')
        light.energy=[62,31][i]
        light.size=[2.6,1.05][i]
        light.color=[(1,0.83,0.6),(1,0.78,0.55)][i]
        o=bpy.data.objects.new(light.name,light)
        s.collection.objects.link(o)
        o.location=loc
        o.rotation_euler=(Vector((-61.95,3.8,1.75))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
pose('901','072',(44.51,25.44,2.77),(pi/2+0.064,0,0.733),39)
pose('902','072',(43.6,26.67,2.26),(pi/2+0.076,0,0.728),38.5)
pose('903','072',(44.49,25.39,2.48),(pi/2+0.073,0,0.735),40.45)
pose('904','053',(-63.25,-5.1,1.58),(1.667,0,-0.206),32)
pose('905','053',(-63.66,-6.49,1.57),(1.696,0,-0.204),32.2)
pose('906','053',(-63.45,-5.67,1.36),(1.712,0,-0.209),30)
pose('907','101',(28.45,5.25,4.14),(1.282,0,-2.62),28)
pose('908','101',(28.30,5.70,4.33),(1.248,0,-2.61),30)
pose('909','101',(28.65,5.27,4.15),(1.261,0,-2.575),30.7)
for k in views:
    n=int(k)-901
    location,style=divmod(n,3)
    s.camera=cams[k]
    s.render.filepath=str(out/(mode+k+'.jpg'))
    mist.start=(13,5,10)[style]
    mist.depth=[(105,98,72),(44,46,41),(46,58,66)][location][style]
    mist.falloff=['QUADRATIC','LINEAR','QUADRATIC'][style]
    factor.inputs[1].default_value=[(0.52,0.41,0.59),(0.37,0.18,0.25),(0.54,0.51,0.54)][location][style]
    glow.mix=-0.48
    mix.inputs[2].default_value=[(0.92,0.825,0.758,1),(0.61,0.68,0.76,1),(0.70,0.72,0.81,1)][style]
    direct=[[(0.76,0.82,-0.54),(-1,0.38,-0.45),(-0.88,0.52,-0.49)],
            [(0.23,1,-0.21),(-0.45,1,-0.31),(0.12,1,-0.38)],
            [(-1,-0.65,-0.61),(0.35,-1,-0.63),(-0.82,0.06,-0.87)]][location][style]
    sun.rotation_euler=Vector(direct).to_track_quat('-Z','Y').to_euler()
    sun.data.energy=[3.35,3.8,4.2][style]
    sun.data.angle=[0.060,0.094,0.035][style]
    sun.data.color=[(1,0.79,0.62),(1,0.75,0.50),(1,0.82,0.57)][style]
    background=s.world.node_tree.nodes['Background']
    background.inputs['Strength'].default_value=(1.34,1.04,1.20)[style]
    background.inputs['Color'].default_value=(0.51,0.58,0.70,1)
    s.view_settings.exposure=[0.32,0.35,0.43][style]
    if location==0:
        mist.start=12
        mist.depth=114
        factor.inputs[1].default_value=(0.45,0.25,0.48)[style]
        mix.inputs[2].default_value=(0.60,0.64,0.68,1)
        sun.data.color=(1,0.86,0.69)
    elif location==1:
        sun.rotation_euler=Vector(((-0.15,1,-0.23),(0.07,1,-0.32),(0.04,1,-0.4))[style]).to_track_quat('-Z','Y').to_euler()
        sun.data.energy=3.0
        sun.data.angle=0.075
    else:
        mist.start=4
        mist.depth=56
        factor.inputs[1].default_value=(0.59,0.43,0.6)[style]
        mix.inputs[2].default_value=(0.54,0.52,0.58,1)
        sun.data.color=(1,0.89,0.74)
    if location==2:
        s.render.resolution_y=int(side)*3//4
        s.camera=cams['101']
        mist.start=7
        mist.depth=40
        factor.inputs[1].default_value=0.46
        background.inputs['Strength'].default_value=1.5
        sun.rotation_euler=Vector((0.31,-1,-0.61)).to_track_quat('-Z','Y').to_euler()
    if location==0:
        mist.start=12
        mist.depth=108
        factor.inputs[1].default_value=0.39
        mix.inputs[2].default_value=(0.68,0.69,0.75,1)
        sun.data.energy=3.12
        sun.data.color=(1,0.84,0.74)
    if location==1:
        sun.data.energy=2.28
        sun.data.angle=0.12
        sun.data.color=(1,0.85,0.70)
    print('PROOF',k,s.name,flush=True)
    bpy.ops.render.render(write_still=True,scene=s.name)
