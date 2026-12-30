"""Raking view for checking the window gap. Render only, never save the file."""
import bpy,runpy,sys
from mathutils import Vector
from pathlib import Path
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
path=Path(__file__).with_name('seat.py')
api=runpy.run_path(str(path))
scene,obj=api['view']()
def mat(name,color):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=0.82
    return m
stone=mat('Clay',(0.49,0.445,0.385))
bronze=mat('Window outlines',(0.21,0.125,0.075))
wall=mat('Wall',(0.37,0.40,0.41))
panel=mat('Panel',(0.098,0.11,0.13))
for slot in obj.material_slots:
    name=slot.material.name.split('.')[0]
    slot.link='OBJECT'
    slot.material=wall if name in ('brick','darkbrick') else stone if name=='stone' else panel if name in ('rose','door','glass') else bronze
for o in scene.objects:
    if o.type=='MESH' and o!=obj:o.hide_render=True
world=bpy.data.worlds.new("Inspection")
world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.44,0.47,0.51,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=1.1
scene.world=world
scene.use_nodes=False
scene.render.use_compositing=False
scene.render.engine='CYCLES'
scene.cycles.samples=24
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=2
scene.render.resolution_x=1200
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=95
scene.view_settings.exposure=-0.05
lamp=next(o for o in scene.objects if o.type=='LIGHT' and o.data.type=='SUN')
lamp.rotation_euler=Vector((-0.9,0.39,-1.16)).to_track_quat('-Z','Y').to_euler()
lamp.data.angle=0.14
lamp.data.energy=3
camera=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
scene.collection.objects.link(camera)
camera.data.type='ORTHO'
camera.data.clip_start=0.02
camera.data.clip_end=90
for step in range(2):
    if step==1:
        api['repair']()
    scene.camera=camera
    for i,(target,offset,width) in enumerate([
        ((4.4,26.26,3.83),(7.5,2.38,-1.3),3.35),
        ((4.4,26.26,3.83),(7.5,0.45,-1.9),3.92),
        ((4.4,26.26,3.67),(7.5,-4.25,-0.77),4.34),
    ]):
        camera.data.ortho_scale=width
        camera.location=Vector(target)+Vector(offset)
        camera.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=str(out/('cycles'+str(920+step*3+i)+'.jpg'))
        bpy.ops.render.render(write_still=True,scene=scene.name)
    scene.camera=next(o for o in scene.objects if o.name.startswith('146 ') and o.type=='CAMERA')
