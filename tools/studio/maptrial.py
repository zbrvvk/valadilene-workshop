from pathlib import Path
import bpy,runpy
tool=runpy.run_path(str(Path(__file__).with_name('city_views.py')))
town=bpy.context.scene
tool['create'](town)
for name,title,focus,direction,width,x,y in tool['PLATES']:
    s=bpy.data.scenes[name]
    bpy.context.window.scene=s
    s.render.resolution_percentage=60
    s.render.filepath=str(Path('proofs')/(name[:2]+'proof.png'))
    print('DRAW',s.name)
    bpy.ops.render.render(write_still=True,scene=name)
