"""Make reference-camera proofs from the reopened v84.1 scene."""
import bpy, sys, os, traceback, subprocess
from pathlib import Path
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
mode, side, quality, *views = sys.argv[sys.argv.index('--')+1:]
prefix={'145':'02 ', '146':'03 '}[views[0]]
s=next(x for x in bpy.data.scenes if x.name.startswith(prefix))
s.render.engine='CYCLES'
s.frame_set(s.frame_current)
import runpy
runpy.run_path(str(Path(__file__).with_name('streets.py')))['finish_street'](s)
bpy.context.window.scene=s
if prefix=='03 ':
    runpy.run_path(str(Path(__file__).with_name('seat.py')))['repair']()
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
s.cycles.max_bounces=6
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
