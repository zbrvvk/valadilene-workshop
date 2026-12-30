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
        if int(views[0])>=840:
            o.hide_render=True
        else:
            for m in o.data.materials:
                if not m or not m.node_tree: continue
                nt=m.node_tree
                for n in list(nt.nodes):
                    if n.type=='PRINCIPLED_VOLUME':
                        density=n.inputs['Density']
                        factor=0.28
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

# Clay maquette. Group existing objects by material, keep all meshes intact.
def clay(name,color,rough=0.88,metal=0.0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    ao=m.node_tree.nodes.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value=1.6
    ao.inputs['Color'].default_value=(*color,1)
    ao.samples=3
    m.node_tree.links.new(ao.outputs[0],p.inputs['Base Color'])
    return m
bone=clay('Ivory',(0.75,0.68,0.54))
woods=clay('Forest',(0.23,0.29,0.27))
canal=clay('Water',(0.085,0.17,0.2),0.32,0.11)
earth=clay('Land',(0.41,0.445,0.38))
rail=clay('Metal',(0.35,0.27,0.18),0.53,0.24)
for o in s.objects:
    if o.type=='LIGHT' and o!=sun:
        o.hide_render=True
    if o.type not in ('MESH','CURVE','FONT') or o.hide_render:
        continue
    for m in o.material_slots:
        hint=(o.name+' '+m.name).lower()
        orig=m.name.lower()
        mat=bone
        if any(t in hint for t in ('ель ·','épicéa','aulne','érable','pin ','pin.','fougère','tilleuls','ветви','sapin','хвоя','feuillage',' conif','дерев','сосна','haie','ветки','branch','подлес','лес ·','ивы','футай','brindilles','аиг','aiguilles')):
            mat=woods
        if any(t in orig for t in ('terre ','herbe','sol ','pelous','gazon','mousse','grass','humus','prairie','herb','lichen',' leaves',' if','feuille')) or o.name.lower().startswith(('sol','fond de vallée','canal • assise','jardin ouest','crête ','камень и мох')):
            mat=earth
        if any(t in orig for t in ('lac',' eau','water','canal','onde','rivière • onde')) or o.name=='Canal':
            mat=canal
        if any(t in orig for t in ('toled','tôle','zinc','plomb','bronze','acier','cuivre','черепица','кровл','крыша','fonte')):
            mat=rail
        if 860<=int(views[0])<870:
            mat=bone if mat!=canal else canal
        m.link='OBJECT'
        m.material=mat
sun.rotation_euler=Vector((0.89,0.47,-0.86)).to_track_quat('-Z','Y').to_euler()
sun.data.color=(1,0.90,0.78)
sun.data.energy=2.95
sun.data.angle=0.15
s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.93
s.view_settings.exposure=-0.16
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.render.use_persistent_data=True
for i in [850,860]:
    pose(str(i+1),'067',(3,31,2),(-0.67,1,-1.07),50,177)
    pose(str(i+2),'067',(-7,26,3),(-0.32,1,-0.86),50,143)
    pose(str(i+3),'067',(-10,26,4),(-0.73,1,-0.69),50,103)
    pose(str(i+4),'067',(3,26,3),(0.14,1,-1.62),50,189)
# Scale model: omit individual grass blades and use a common terrain finish.
for obj in s.objects:
    if obj.type!='MESH': continue
    name=obj.name.lower()
    if name.startswith(('cour • parterres | ', "chemin de l'usine | ", "tilleuls | ", "jardin ouest | ")) and any(name.endswith(u) for u in ('if3','if0','herbec','herbes')):
        obj.hide_render=True
    if name.startswith(('lxxx · cour • brins', 'parvis • herbe |', 'x 11 · gare • friche','lxxx · pluie au pied des réverbères')):
        obj.hide_render=True
    if name.startswith(('sol.','sol ','fond de vallée','labyrinthe • prairie','cour • fond','passerelle • rive ouest | cobble','chemin de l\'usine | herbec','liaison • sol')) or name=='sol':
        for slot in obj.material_slots:
            slot.link='OBJECT'
            slot.material=earth
sun.data.angle=0.105
s.view_settings.exposure=-0.08
pose('855','067',(3,24,2),(-0.67,1,-1.07),50,199)
pose('856','067',(0,28,2),(-0.48,1,-1.04),50,185)
pose('857','067',(0,28,2),(-0.96,1,-0.65),50,149)
pose('858','067',(2,28,2),(0.06,1,-2.62),50,208)
for a in s.objects:
    if a.type!='MESH' or a.hide_render: continue
    pts=[a.matrix_world@Vector(v) for v in a.bound_box]
    lo,hi=[Vector(fn(row) for row in zip(*pts)) for fn in (min,max)]
    if (-0.12 < hi.z < 1 and (hi.x-lo.x)*(hi.y-lo.y)>20 and hi.x>-25 and lo.x<30 and hi.y>14 and lo.y<50):
        print('PLANE',a.name,tuple(round(q,2) for q in lo),tuple(round(q,2) for q in hi),[m.name for m in a.material_slots][:3])
        if hi.z<0.015 and not any(m.material==canal for m in a.material_slots):
            for m in a.material_slots:
                m.link='OBJECT'
                m.material=earth
pose('871','067',(3,24,2),(-0.67,1,-1.07),50,199)
pose('872','067',(2,28,2),(0.06,1,-2.62),50,208)
# Show the continuous site base instead of overlapping lawn panels.
for a in s.objects:
    if a.type!='MESH': continue
    if a.name.startswith(('Labyrinthe • prairie | mousseM','Labyrinthe • croisements | mousseM','Passerelle • rive ouest | cobble','Labyrinthe • allée | mousseM')):
        a.hide_render=True
    if a.name.startswith(('Plateforme','Cour • Bassin octogonal | pavage','Cour • Parterres | marbre','Jardin ouest | marbre','Jardin ouest | dalleV','Jardin ouest | pavage')):
        for m in a.material_slots:
            m.link='OBJECT'
            m.material=bone
p=next(n for n in earth.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
for l in list(p.inputs['Base Color'].links):earth.node_tree.links.remove(l)
pose('873','067',(3,24,2),(-0.67,1,-1.07),50,199)
pose('874','067',(2,28,2),(0.06,1,-2.62),50,208)
pose('875','067',(3,24,2),(-0.96,1,-0.80),50,184)
from bpy_extras.object_utils import world_to_camera_view
pose('876','067',(10,36,1),(0,0,-1),50,208)
pose('877','067',(8,28,1),(0,0,-1),50,182)
pose('878','067',(-15,26,2),(-0.67,1,-0.72),50,91)
pose('879','067',(50,-2,2),(0.85,1,-0.85),50,99)
pose('880','067',(40,36,2),(0.95,-1,-0.8),50,110)
for k in views:
    if k in ('876','877'):
        s.render.resolution_y=int(side)*7//8
        cams[k].rotation_euler=(0,0,0)
        cams[k].data.sensor_fit='HORIZONTAL'
        bpy.context.view_layer.update()
        for key in ['053','058','067','079','109','179']:
            pt=cams[key].matrix_world.translation
            screen=world_to_camera_view(s,cams[k],pt)
            print('PIXEL',k,key,tuple(screen))

    s.camera=cams[k]
    s.render.filepath=str(out/(mode+k+'.jpg'))
    print('PROOF',k,s.name,flush=True)
    bpy.ops.render.render(write_still=True,scene=s.name)
