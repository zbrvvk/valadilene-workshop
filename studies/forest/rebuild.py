"""Blender 4.3.2. Apply to an unmodified v84 Community file, passing -- new-file.blend.
Alternative path through the existing gap. Does not locate the original game's gate.
"""
from pathlib import Path
from mathutils import Vector
import bpy as b, hashlib,sys,math
scene=b.context.scene
with open(b.data.filepath,'rb') as f:
 assert hashlib.file_digest(f,'sha256').hexdigest()=='cb5f4f1be7e0a92f3909eb23f6bc9bd0828d2733e7d0949e733443d7e34635d3'
output=Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert output.suffix=='.blend' and not output.exists()
# Offset the track and both kerbs together. Preserve metre coordinates at both ends.
stations=[(47,62,.915),(50.30,63.62,.775),(59.65,63.62,.775),(62,62,.915)]
nodes=[]
for x,y,w in stations:nodes.append((Vector((x,y)),w))
def normal(i):
 a=nodes[i+1][0]-nodes[i][0]
 return Vector((-a.y,a.x)).normalized()
def remesh(name,off,low,high):
 obj=scene.objects[name]
 W=obj.matrix_world
 inverse=W.inverted()
 old=obj.data
 assert len(old.vertices)==8 and len(old.materials)==1
 coords=[]
 for i,(pt,w) in enumerate(nodes):
  if i==0 or i==len(nodes)-1:
   N=Vector((0,1))
  else:
   N=(normal(i-1)+normal(i)).normalized()
   N=N/N.dot(normal(i))
  for d,z in [(-1,low),(1,low),(1,high),(-1,high)]:
   side=d*w if off==0 else off*w+d*.051
   p=pt+N*side
   coords.append(inverse@Vector((p.x,p.y,z)))
 faces=[(0,3,2,1),(12,13,14,15)]
 for i in range(0,12,4):
  for j in range(4):
   k=(j+1)%4
   faces.append((i+j,i+k,i+4+k,i+4+j))
 mesh=b.data.meshes.new('LXXXV • '+name)
 mesh.from_pydata(coords,[],faces)
 mesh.materials.append(old.materials[0])
 assert not mesh.validate()
 mesh.update()
 obj.data=mesh
 if not old.users:b.data.meshes.remove(old)
 print('Path',name,len(mesh.vertices),len(mesh.polygons),flush=True)
remesh('Allée.011',0,-.114,.028)
remesh('Bordure.022',1,-.068,.044)
remesh('Bordure.023',-1,-.068,.044)
tree=scene.objects['183 · Sapins • vallée.945']
if tree.data.users>1:tree.data=tree.data.copy()
W=tree.matrix_world
inv=W.inverted()
n=0
for v in tree.data.vertices:
 p=W@v.co
 if p.y<=62.1 or p.z>4.5:continue
 # Keep trunk and upper crown where they were. Shorten only the low north-facing twigs.
 mix=min(1,max(0,(4.5-p.z)/1.7))
 p.y-=.67*(p.y-62.1)*mix
 v.co=inv@p
 n+=1
tree.data.update()
assert n>0
print('Adjusted',n,flush=True)
b.context.view_layer.update()
b.context.preferences.filepaths.file_preview_type='NONE'
assert 'FINISHED' in b.ops.wm.save_as_mainfile(filepath=str(output),copy=True,compress=True,relative_remap=False)
