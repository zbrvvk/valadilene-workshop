"""Try a single numeric edit on a separate copy of the exact community build."""
import bpy
import hashlib
import sys
import runpy
from pathlib import Path

c=runpy.run_path(str(Path(__file__).with_name('check.py')))
check=c['require']
source=Path(bpy.data.filepath).resolve()
with source.open('rb') as fh:
    h=hashlib.sha256()
    for buf in iter(lambda: fh.read(1024*1024),b''):
        h.update(buf)
check(h.hexdigest() in c['RELEASES'].values(), 'Use a verified community release')
inp,out=map(Path,sys.argv[sys.argv.index('--')+1:])
check(out.suffix=='.blend' and not out.exists() and not out.is_symlink() and out.resolve()!=source,'Use a new .blend filename')
p=c['load_proposal'](inp)
check(h.hexdigest()==c['RELEASES'][p['release']], 'The proposal and model versions must match')
obj=bpy.data.objects.get(p['object'])
check(obj is not None and obj.type=='MESH' and not obj.constraints and not obj.animation_data,'Requires a static mesh')
cams=[o for o in bpy.data.objects if o.type=='CAMERA' and o.name.startswith(p['view']+' ')]
check(len(cams)==1,'Unknown camera')
scenes=[s for s in bpy.data.scenes if cams[0].name in s.objects and obj.name in s.objects]
if p['release'] in ('v84.1', 'v84.2'):
    # The town and the church skyline share the same objects.
    want_sky = p['view']=='179'
    scenes=[s for s in scenes if s.name[:2] in ('01','02','03','04')
            and s.name.startswith('04 ') == want_sky
            and obj.name in s.view_layers[0].objects]
check(len(scenes)==1,'Camera and mesh must belong to one scene')
scene=scenes[0]
bpy.context.window.scene=scene
scene.camera=cams[0]
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D' and not area.spaces.active.use_local_camera:
            area.spaces.active.camera=scene.camera
scale=scene.unit_settings.scale_length if scene.unit_settings.system!='NONE' else 1
old=tuple(obj.location)
obj.location=tuple(v+d/(1000*scale) for v,d in zip(old,p['delta_mm']))
bpy.context.view_layer.update()
check(tuple(obj.location)!=old, 'Displacement smaller than numerical precision')
print('TRIAL',obj.name,old,tuple(obj.location))
check('FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),copy=True,compress=True),'Save failed')
