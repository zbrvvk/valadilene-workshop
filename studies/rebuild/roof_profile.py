"""CXXVI. Roof volumes on the north side of Grand-Rue.

Use the original three copper sheets as survey sections. Extend their
front edges into solid eaves, return the two arches over the upper bays
and connect the isolated chimney to the ridge of the recessed house.
Dimensions are a working interpretation of the front elevation in 058.
"""
from pathlib import Path
from math import sin,cos,pi
import sys
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from slope import _coords
FLAG = 'roof_profile'
PREFIX = 'Grand-Rue • '
BAKER = PREFIX+'Boulangerie | '
BAYS = PREFIX+'Maison aux trois baies | '
ROW = PREFIX+'Maisons en retrait | '
NAMES = ('Bakery · eaves and arched hood','Three bays · upper envelope',
         'Recessed house · shoulder of the flue')


def finish(name,colors,rough):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colors[1],1.)
    mat.use_nodes = True
    nodes,links = mat.node_tree.nodes,mat.node_tree.links
    shader = nodes['Principled BSDF']
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Specular IOR Level'].default_value = .24
    coords = nodes.new('ShaderNodeNewGeometry')
    coords.location = -990,90
    def grain(scale,y):
        n = nodes.new('ShaderNodeTexNoise')
        n.location = -760,y
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 5.
        n.inputs['Roughness'].default_value = .74
        links.new(coords.outputs['Position'],n.inputs['Vector'])
        return n.outputs[0]
    shade = nodes.new('ShaderNodeValToRGB')
    shade.location = -490,210
    low,high = shade.color_ramp.elements
    low.position,high.position = .31,.69
    low.color,high.color = (*colors[0],1.),(*colors[2],1.)
    shade.color_ramp.elements.new(.5).color = mat.diffuse_color
    links.new(grain(1.82,200),shade.inputs[0])
    links.new(shade.outputs[0],shader.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = -360,-155
    bump.inputs['Distance'].default_value = .013
    bump.inputs['Strength'].default_value = .43
    links.new(grain(26,-185),bump.inputs['Height'])
    links.new(bump.outputs[0],shader.inputs['Normal'])
    return mat


class Solid:
    def __init__(self):
        self.p,self.f,self.m = [],[],[]

    def sweep(self,rings,slot=0):
        a = len(self.p)
        n = len(rings[0])
        start = len(self.f)
        for j,r in enumerate(rings):
            assert len(r)==n
            self.p.extend(r)
            k = a+n*j
            if j==0:
                self.f.append(tuple(reversed(range(k,k+n))))
                continue
            for i in range(n):
                l,h = k+i,k+(i+1)%n
                self.f.append((l-n,h-n,h,l))
        self.f.append(tuple(range(k,k+n)))
        self.m.extend([slot]*(len(self.f)-start))

    def emit(self,name,base,materials):
        import bmesh
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.p,[],self.f)
        for mat in materials:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',np.asarray(self.m,dtype=np.int32))
        assert not mesh.validate()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(name,mesh)
        for coll in base.users_collection:
            coll.objects.link(obj)
        return obj


def arched(roof,points,offset,span):
    # Each source quad runs front, back, back, front. Follow the curved
    # section instead of using a flat cap across the window.
    block = points.reshape(-1,4,3)[offset:offset+40]
    path = np.vstack([block[:,0],block[-1,3]])
    ends = abs(block[:-1,3]-path[1:-1])
    assert ends[:,[0,2]].max() < .0001 and ends[:,1].max() < .013
    path[1:-1,1] = .5*(path[1:-1,1]+block[:-1,3,1])
    tangent = np.gradient(path[:,[0,2]],axis=0)
    outer = np.c_[tangent[:,1],-tangent[:,0]]
    outer /= np.linalg.norm(outer,axis=1)[:,None]
    assert outer[20,1]>.99
    def run(lo,hi,front,back,slot):
        rows = []
        for j,((x,y,z),(dx,dz)) in enumerate(zip(path,outer)):
            lip = span*(.52+.48*sin(pi*j/40))
            rows.append([(x+dx*w,y-lip+d,z+dz*w) for w,d in
                         [(lo,front),(hi,front),(hi,back+lip),(lo,back+lip)]])
        roof.sweep(rows,slot)
    run(-.085,.05,0.,.53,0)
    run(-.118,.086,-.027,-.17,1)


def bake(roof,sheet):
    # Carry the roof out from the first full row of standing seams.
    rows = []
    for x in np.linspace(-38.80,-32.85,30):
        rows.append([(x,y,z) for y,z in ((-.48,8.04),(-.78,7.86),(-1.04,7.82),
                     (-1.02,7.64),(-.63,7.45),(.12,7.32),(.12,7.86))])
    roof.sweep(rows)
    roof.sweep([[(x,y,z) for y,z in ((-1.065,7.85),(-1.075,7.66),(-.94,7.61),(-.94,7.85))]
                for x in (-38.85,-32.81)],1)
    for x in (-38.21,-35.76,-33.25):
        roof.sweep([[(u,y,z) for y,z in ((-.955,7.7),(.04,7.7),(.04,6.45),(-.15,6.45),
                                         (-.38,6.99),(-.68,7.34),(-.955,7.52))]
                    for u in (x-.09,x+.09)],0)
    arched(roof,sheet,40,.85)
    # The broad base dies into both slopes of the main roof.
    rings = []
    for z,r in ((7.68,.724),(8.64,.689),(9.05,.66),(10.12,.567),(11.78,.426),(12.08,.416)):
        rings.append([(-37.41+r*1.10*cos(2*pi*i/20),.105+r*.95*sin(2*pi*i/20),z) for i in range(20)])
    roof.sweep(rings,2)


def bays(roof,sheet):
    arched(roof,sheet,80,1.01)
    # The shared flue over the left edge of the arched bay must meet
    # the rising roof on its street side too.
    stack = []
    for z,r in ((6.13,.61),(7.45,.662),(8.27,.654),(9.04,.49)):
        stack.append([(-27.26+r*cos(2*pi*i/20),.386+max(0.,8.27-z)*.349+r*sin(2*pi*i/20),z) for i in range(20)])
    roof.sweep(stack,2)
    for lo,hi in ((-29.96,-27.10),(-24.60,-22.73)):
        roof.sweep([[(x,y,z) for y,z in ((.22,6.43),(.01,6.26),(-.20,6.23),
                    (-.22,6.045),(-.02,5.98),(1.16,5.89),(1.16,6.39))]
                    for x in (lo,hi)])
        roof.sweep([[(x,y,z) for y,z in ((-.255,6.08),(-.255,6.24),(-.135,6.25),(-.135,6.05))]
                    for x in (lo-.021,hi+.021)],1)


def return_wall(roof):
    # Rise from the roof itself, curving up into the large flue to the left.
    rings = []
    for t in np.linspace(0,1,39):
        x = -24.25+t*3.52
        h = 10.99+2.47*(1.-t**.53)+.13*(1.-t)
        y = 4.15+.73*t
        rings.append([(x,y,9.34),(x,y,h),(x,6.49,h),(x,6.49,9.34)])
    roof.sweep(rings,2)
    roof.sweep([[(x,y-.065,h-.025),(x,y-.065,h+.068),
                 (x,6.56,h+.068),(x,6.56,h-.025)]
                for x,y,h in (r[1] for r in rings)],0)


def roofline(town):
    metal = finish('Street · tarnished sheet',[(.018,.016,.014),(.053,.045,.038),(.107,.09,.068)],.52)
    rim = finish('Street · smoke darkened lip',[(.006,.005,.004),(.024,.02,.016),(.060,.055,.049)],.61)
    clay = finish('Street · flue casing',[(.042,.031,.021),(.085,.068,.046),(.158,.129,.087)],.82)
    for name,prefix,make in zip(NAMES,(BAKER,BAYS,ROW),(bake,bays,None)):
        obj = town.objects[prefix+'toleD']
        roof = Solid()
        if make:
            make(roof,_coords(obj))
        else:
            return_wall(roof)
        roof.emit(name,obj,[metal,rim,clay])
    for label in (BAKER,BAYS):
        obj = town.objects[label+'chamois']
        mat = obj.data.materials[0].copy()
        if obj.data.users>1:
            obj.data = obj.data.copy()
        obj.data.materials[0] = mat
        nodes = mat.node_tree.nodes
        bricks = nodes['Brick Texture']
        bricks.inputs['Color1'].default_value = (.36,.312,.206,1.)
        bricks.inputs['Color2'].default_value = (.231,.198,.127,1.)
        bricks.inputs['Mortar'].default_value = (.156,.141,.117,1.)
        bricks.inputs['Mortar Size'].default_value = .008
        nodes['Bump'].inputs['Strength'].default_value = .33
        nodes['Mix (Legacy).003'].inputs[2].default_value = (.92,.966,.927,1.)
    bpy.context.view_layer.update()


def verify(town):
    import bmesh
    from bridge import _islands
    assert town.get(FLAG)=='CXXVI'
    for name,prefix,expected in zip(NAMES,(BAKER,BAYS,ROW),(8,7,2)):
        obj = town.objects[name]
        mesh = obj.data
        p = _coords(obj)
        assert p[:,2].min()>5.8
        bm = bmesh.new()
        bm.from_mesh(mesh)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges),name
        assert min(f.calc_area() for f in bm.faces)>1e-7
        bm.free()
        groups = list(_islands(mesh))
        assert len(groups)==expected,(name,len(groups))
        # Every new volume must intersect the original house or join
        # another piece that does. Include the original roof return.
        reference = [o for o in town.objects if
                     o.type=='MESH' and not o.hide_render and
                     o.name.startswith((prefix,prefix.replace(PREFIX,'Retour • ')))]
        def tree(objs):
            points,faces = [],[]
            for item in objs:
                faces.extend([tuple(i+len(points) for i in f.vertices) for f in item.data.polygons])
                points.extend(_coords(item).tolist())
            return BVHTree.FromPolygons(points,faces)
        base = tree(reference)
        index = np.empty(len(p),dtype=int)
        for i,g in enumerate(groups):
            index[g] = i
        label = [index[f.vertices[0]] for f in mesh.polygons]
        shell = tree([obj])
        attached = {label[i] for i,j in shell.overlap(base)}
        pairs = {(label[i],label[j]) for i,j in shell.overlap(shell) if label[i]!=label[j]}
        for _ in groups:
            attached.update(i for i,j in pairs if j in attached)
        missing = set(range(expected))-attached
        assert not missing,(name,missing)
        print('North frontage',name,len(attached),'connected volumes, height span',
              np.round([p[:,2].min(),p[:,2].max()],3))
    return set()


def build(town):
    assert town.get('far_bank_profile') and not town.get(FLAG)
    roofline(town)
    town[FLAG] = 'CXXVI'
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXXVI')
