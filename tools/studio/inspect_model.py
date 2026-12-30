import bpy
from mathutils import Vector
s=max(bpy.data.scenes,key=lambda x:len(x.objects))
bpy.context.window.scene=s
for scene in bpy.data.scenes:
    print('CURRENT',scene.name,len(scene.objects),[l.name for l in scene.view_layers],scene.camera)
for c in s.collection.children_recursive:
    print("GROUP",c.name,len(c.objects),c.hide_render,c.hide_viewport)
for o in s.objects:
    if o.type=='MESH' and (max(o.dimensions)>13 or 'Brume' in o.name or 'Гребень' in o.name):
        points=[o.matrix_world @ Vector(p) for p in o.bound_box]
        print('EXTENT',o.name,[(round(min(p),2),round(max(p),2)) for p in zip(*points)],o.display_type,o.hide_render,o.hide_viewport,o.visible_camera,len(o.data.polygons))
for n in s.node_tree.nodes:
    print('NODE',n.name,getattr(n,'scene',''),n.type)
print('OTHERS',len(bpy.data.meshes),len(bpy.data.cameras),[t.name for t in bpy.data.texts],len(bpy.data.libraries))
test=s.copy()
print('COPY',test.name,len(test.objects),test.objects[0]==s.objects[0],test.collection.children[0]==s.collection.children[0],test.node_tree==s.node_tree)
for n in test.node_tree.nodes:
    print('OTHER',n.name,getattr(n,'scene',''),n.type)
