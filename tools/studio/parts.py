"""Make temporary solid inspection plates of the two decks and railway steps."""
from pathlib import Path
import bpy,sys
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
s=bpy.context.scene
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
salmon=(0.91,0.245,0.068,1)
cyan=(0.045,0.441,0.566,1)
brass=(0.98,0.61,0.079,1)
for obj in s.objects:
    if obj.type not in ('MESH','CURVE','FONT'):continue
    if obj.display_type in ('WIRE','BOUNDS') or not obj.visible_camera:
        obj.hide_render=True
        continue
    n=obj.name
    obj.color=(0.55,0.54,0.50,1)
    if n=='LXIX · Ступени под аркой':obj.color=salmon
    if n in ('XLIV · Ступени','XLIV · Полки ступеней','XLIV · Боковины нижнего марша','XLIV · Литые тетивы перехода','XLIV · Носики'):obj.color=cyan
    if n in ('Pont • voûte | voiePont','Pont • voûte | pavéPont','Pont • voûte | bordPont','Pont • ferronnerie | fonte','Pont • ferronnerie | ferrurePont','Pont • voûte | fonte'):obj.color=cyan
    if n in ('Pont • escalier | schistePont','Pont • escalier | bordPont','Pont • escalier | rivePont'):obj.color=salmon
    if n in ('Pont • deuxième arche | fonte','Pont • deuxième arche | rivePont'):obj.color=brass
s.render.engine='BLENDER_WORKBENCH'
s.use_nodes=False
s.render.use_compositing=False
s.render.resolution_x=1440
s.render.resolution_y=1080
s.render.resolution_percentage=100
s.display.render_aa='FXAA'
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=95
s.display.shading.light='STUDIO'
s.display.shading.color_type='OBJECT'
s.display.shading.show_cavity=True
s.display.shading.cavity_type='BOTH'
s.display.shading.cavity_valley_factor=1.6
s.display.shading.curvature_valley_factor=1.3
s.display.matcap_ssao_distance=0.36
s.display.matcap_ssao_samples=12
s.display.shading.show_shadows=False
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=0.21
s.view_settings.gamma=1
for key in sys.argv[sys.argv.index('--')+4:]:
    s.camera=cams[key]
    s.render.filepath=str(out/('cycles'+key+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)
