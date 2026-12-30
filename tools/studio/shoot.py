"""Make reference-camera proofs from the untouched v84 scene."""
import bpy, sys, os, traceback
from pathlib import Path
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
mode, side, quality, *views = sys.argv[sys.argv.index('--')+1:]
s=max(bpy.data.scenes,key=lambda x:len(x.objects))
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
s.cycles.volume_bounces=0
s.cycles.sample_clamp_indirect=5
if mode=='cycles':
    for k in views:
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
            rv.view_camera_zoom=28
            bpy.context.view_layer.objects.active=cams[k]
            area.tag_redraw()
            yield 4.0
            print('SCREEN',k, area.width,area.height, flush=True)
            bpy.ops.screen.screenshot(filepath=str(out/('screen'+k+'.png')))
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
