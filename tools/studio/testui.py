"""Capture the saved Blender window and test switching linked scenes in the UI."""
from pathlib import Path
import bpy,sys,subprocess,traceback,os
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
win=bpy.context.window
area=max((a for a in win.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width)
space=area.spaces.active
rv=space.region_3d
def shots():
    for scene, tag in [('01','startup'), ('06','rooftop'), ('05','plan'), ('03','street'), ('02','bend'), ('01','return')]:
        s=next(sc for sc in bpy.data.scenes if sc.name.startswith(scene+' '))
        if s!=win.scene:
            win.scene=s
        area.tag_redraw()
        yield 7.0
        print('SHOW',tag,s.name,space.camera.name if space.camera else '-',s.camera.name,rv.view_perspective,rv.view_camera_zoom,flush=True)
        if space.camera!=s.camera or rv.view_perspective!='CAMERA':
            print('RESET',tag,flush=True)
            rv.view_perspective='CAMERA'
            space.camera=s.camera
        if tag in ('plan','street','bend'):
            rv.view_camera_zoom=-3 if tag=='plan' else 2
        if tag=='rooftop':
            rv.view_camera_zoom=17
        area.tag_redraw()
        yield 4.0
        if tag!='return':
            subprocess.run(['import','-window','root',str(out/(tag+'.png'))],check=True)
            yield 1
    bpy.ops.wm.quit_blender()
frames=shots()
def step():
    try:return next(frames,None)
    except Exception:
        traceback.print_exc()
        os._exit(1)
bpy.app.timers.register(step, first_interval=3)
