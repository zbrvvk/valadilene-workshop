import bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene
o=s.objects['Rivière • relief | cuivre']
m=o.data
def islands(m):
    adj=[[] for v in m.vertices]
    for e in m.edges:
        a,b=e.vertices
        adj[a].append(b)
        adj[b].append(a)
    seen=set()
    for i in range(len(adj)):
        if i in seen:continue
        queue=[i]
        seen.add(i)
        for v in queue:
            for a in adj[v]:
                if a not in seen:
                    queue.append(a)
                    seen.add(a)
        yield sorted(queue)
def box(vs):
    return [Vector(f(row) for row in zip(*vs)) for f in (min,max)]
b=[]
for ii in islands(m):
    vs=[o.matrix_world@m.vertices[i].co for i in ii]
    lo,hi=box(vs)
    c=(lo+hi)/2
    if -25.5<c.x<-23 and 20<c.y<24 and -0.5<c.z<3.6:
        b.append((ii,c,(hi-lo).length/2))
print('RIVETS',len(b),len(m.vertices),len(m.polygons),m.users,len(m.materials),m.shape_keys)
trees=[]
for a in s.objects:
    if a.type!='MESH' or a==o or a.hide_render or a.display_type=='WIRE' or a.name not in s.view_layers[0].objects:continue
    lo,hi=box([a.matrix_world@Vector(v) for v in a.bound_box])
    if any(hi[i]<n or lo[i]>p for i,(n,p) in enumerate([(-26,-22),(19.8,24.5),(-1,4)])): continue
    if len(a.data.vertices)>150000:print('LARGE',a.name,len(a.data.vertices))
    tri=BVHTree.FromPolygons([a.matrix_world@v.co for v in a.data.vertices],[tuple(p.vertices) for p in a.data.polygons])
    trees.append((tri,a.name))
for ii,c,r in b:
    closest=sorted([(hit[-1],name,hit[0]) for t,name in trees if (hit:=t.find_nearest(c,1.8))[-1]!=None],key=lambda t:t[0])
    fmt=lambda vs:tuple(round(q,4) for q in vs)
    print('GAP',min(ii),max(ii),len(ii),fmt(c),round(r,4),[(round(d,4),name,fmt(pt)) for d,name,pt in closest[:2]])
for a in s.objects:
    if a.name.startswith(('Retour • Chaussée','Grand-Rue • Chaussée','Barrage • chaussée')):
        for mat in a.data.materials:
            if not mat or not mat.node_tree: continue
            print('ROAD',a.name,mat.name,[(n.type,[(q.name,q.is_linked,round(q.default_value,3)) for q in n.inputs if q.name in ('Roughness','Metallic','Strength','Distance')]) for n in mat.node_tree.nodes if n.type in ('BSDF_PRINCIPLED','BUMP')])
