from pathlib import Path
import bpy,runpy
tool=runpy.run_path(str(Path(__file__).with_name('lighter.py')))
town=bpy.context.scene
tool['create'](town)
for name,title,focus,direction,width,x,y in tool['PLATES']:
    s=bpy.data.scenes[name]
    bpy.context.window.scene=s
    s.render.resolution_percentage=55
    s.render.filepath=str(Path('proofs')/(name[:2]+'proof.png'))
    print('DRAW',s.name)
    for o in s.objects:
        if o.name.startswith(('Sol.','Canal • assise de prairie','Plateforme')) and o.type=='MESH':
            print('SMOOTH',o.name,len(o.data.vertices),len(o.data.polygons),sum(p.use_smooth for p in o.data.polygons),o.data.has_custom_normals,[(m.type,getattr(m,'width',0)) for m in o.modifiers],o.color[:])
    bpy.ops.render.render(write_still=True,scene=name)
