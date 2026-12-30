"""Make reference-camera proofs from the untouched v84 scene."""
import bpy, sys, os, traceback, subprocess
from pathlib import Path
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
mode, side, quality, *views = sys.argv[sys.argv.index('--')+1:]
s=max(bpy.data.scenes,key=lambda x:len(x.objects))
bpy.context.window.scene=s
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
if '156' in views:
    cam=cams['155'].copy()
    cam.data=cam.data.copy()
    cam.data.lens=15
    cam.data.shift_x=cam.data.shift_y=0
    cam.data.clip_start=0.1
    cam.location=(9.974,71.695,3.548)
    cam.rotation_euler=(1.570796327+0.1445,0,-1.09732)
    s.collection.objects.link(cam)
    cams['156']=cam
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
    # The scene masks the valley mist using a stochastic Object Index pass.
    # Smooth the factor only. The photographed architecture stays sharp.
    tree=s.node_tree
    mix=tree.nodes.get('Mix')
    if mix is not None and mix.type=='MIX_RGB' and mix.inputs[0].is_linked:
        factor=mix.inputs[0].links[0].from_socket
        blur=tree.nodes.new('CompositorNodeBlur')
        blur.filter_type='GAUSS'
        blur.size_x=blur.size_y=max(4, int(side)//160)
        tree.links.new(factor,blur.inputs[0])
        tree.links.new(blur.outputs[0],mix.inputs[0])
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=0.024
    s.cycles.adaptive_min_samples=min(int(quality),8)
    s.cycles.transparent_max_bounces=12
    s.render.image_settings.quality=95
    # Valley haze at the bakery was veiling the windows in reference 058.
    # These settings are temporary and do not touch the release geometry.
    for m in bpy.data.materials:
        if not m.use_nodes or 'Brume de la vallée' not in m.name and 'Eau vive' not in m.name and 'Brume du parc' not in m.name:
            continue
        nt=m.node_tree
        for node in list(nt.nodes):
            if node.type!='PRINCIPLED_VOLUME':
                continue
            density=node.inputs['Density']
            factor=0.32 if 'vallée' in m.name else 0.45
            if density.is_linked:
                src=density.links[0].from_socket
                scale=nt.nodes.new('ShaderNodeMath')
                scale.operation='MULTIPLY'
                scale.inputs[1].default_value=factor
                nt.links.new(src,scale.inputs[0])
                nt.links.new(scale.outputs[0],density)
            else:
                density.default_value*=factor
            print('DENSITY',m.name,factor)
    ridge=bpy.data.objects['179 · Гребень за колокольней']
    print('RIDGE',ridge.name,[c.name for c in ridge.users_collection],ridge.hide_render,ridge.visible_camera,ridge.visible_shadow)
    for k in views:
        ridge.hide_render=k in ('109','110')
        s.camera=cams[k]
        s.render.filepath=str(out/(mode+k+'.jpg'))
        print('PROOF',k,flush=True)
        bpy.ops.render.render(write_still=True,scene=s.name)
else:
    win=bpy.context.window
    area=max((a for a in win.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width)
    space=area.spaces.active
    rv=space.region_3d
    space.shading.type='SOLID'
    space.shading.light='STUDIO'
    space.shading.color_type='SINGLE'
    space.shading.single_color=(0.68,0.65,0.60)
    space.shading.show_cavity=True
    space.shading.cavity_type='BOTH'
    space.shading.curvature_ridge_factor=1.35
    space.shading.curvature_valley_factor=1.4
    space.overlay.show_overlays=True
    space.overlay.show_extras=False
    space.overlay.show_floor=False
    space.overlay.show_axis_x=False
    space.overlay.show_axis_y=False
    space.overlay.show_cursor=False
    space.overlay.show_relationship_lines=False
    space.overlay.show_text=True
    space.overlay.show_stats=False
    space.show_region_ui=False
    space.show_region_toolbar=True
    space.clip_end=650
    for o in bpy.context.selected_objects:
        o.select_set(False)
    def shoot():
        for k in views:
            s.camera=cams[k]
            space.camera=cams[k]
            cams[k].data.passepartout_alpha=0.93
            rv.view_perspective='CAMERA'
            rv.view_camera_offset=(0,0)
            rv.view_camera_zoom=14
            bpy.context.view_layer.objects.active=cams[k]
            space.overlay.show_wireframes=k in ('077','079','155','169','103','176')
            space.overlay.wireframe_opacity=0.22
            space.overlay.wireframe_threshold=0.35
            area.tag_redraw()
            yield 4.0
            print('SCREEN',k, area.width,area.height, flush=True)
            subprocess.run(['import','-window','root',str(out/('screen'+k+'.png'))],check=True)
            yield 0.6
        bpy.ops.wm.quit_blender()
    sequence=shoot()
    def advance():
        try:
            return next(sequence,None)
        except Exception:
            traceback.print_exc()
            os._exit(1)
    bpy.app.timers.register(advance, first_interval=2)
