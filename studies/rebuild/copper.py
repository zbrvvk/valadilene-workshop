"""Fit the scrollwork to the open dormer and weather its copper roof."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import _islands
from climb_study import street_view
from station_name import write, age
from turn import _coords, _faces

PREFIX = 'Manoir • lucarne ouverte | '
ROOF = 'Manoir • feuilles de cuivre | '
FLAG = 'copper_cheeks'
MID = -79.37
FACE = -73.489
VIEWS = (
    ('Open shutters',(-79.045,-79.16,10.44),(-79.46,-73.56,9.94),53.),
    ('Wrought iron',(-80.01,-74.87,9.98),(-79.84,-73.488,9.84),53.),
)


def taper(panel,p):
    # Width of each horizontal strip from the straight jamb to the outer seam.
    q = _coords(panel)
    q = q[(abs(q[:,1]-FACE)<.0001)&(q[:,0]<MID)&(q[:,2]<10.25)]
    z = np.unique(q[:,2])
    edge = np.array([MID-q[q[:,2]==v,0].min() for v in z])
    assert len(z)>17 and edge[0]>.59
    return np.interp(p[:,2],z,edge)


def fit(town):
    iron = town.objects[PREFIX+'ferForgé']
    panel = town.objects[PREFIX+'patteLucarne']
    p = _coords(iron)
    assert len(p)==4440 and abs(p[:,1].max()+73.5)<.0001
    # Keep each curl legible on the tapered sheet. The upper scroll used
    # to extend beyond the seam. Give the metal a shallow key into the plate.
    radius = abs(p[:,0]-MID)
    outside = taper(panel,p)
    sign = np.sign(p[:,0]-MID)
    for g in _islands(iron.data):
        assert len(g)==12
    # Five pairs of matching curls, one on either cheek at each height.
    for low,high in ((9.54,9.65),(9.65,9.75),(9.75,9.85),(9.85,9.95),(9.95,10.05)):
        mask = (p[:,2]>=low)&(p[:,2]<high)
        a,b = radius[mask].min(),radius[mask].max()
        t = (radius[mask]-a)/(b-a)
        p[mask,0] = MID+sign[mask]*(.399+t*(outside[mask]-.406))
    p[:,1] += .01175
    iron.data = iron.data.copy()
    write(iron,p)
    age(iron,0,(.27,.22,.19),.53,.44,area='Dormer')
    age(panel,0,(.86,.82,.74),.48,.36,area='Dormer')


def shutters(town):
    for part in ('volets','retourLucarne'):
        obj = town.objects[PREFIX+part]
        p = _coords(obj)
        # The hinge barrels are fixed. Turn only the two leaves and their
        # edge frames, using complete connected pieces on each side.
        for group in _islands(obj.data):
            q = p[group]
            if q[:,1].min()>-73.56:
                continue
            assert q[:,1].max()<-73.49 or len(group)==16
            side = np.sign(q[:,0].mean()-MID)
            pivot = np.array([MID+side*.354,-73.502])
            if part=='volets':
                # Seat the louvres inside the stiles on both ends.
                axis = np.array([side*.0428,-.2937])
                across = np.array([-axis[1],axis[0]])/np.linalg.norm(axis)
                offset = (q[:,:2]-pivot) @ across
                q[:,:2] -= (.26*offset)[:,None]*across
            angle = np.radians(-side*22.)
            c,s = np.cos(angle),np.sin(angle)
            p[group,:2] = (q[:,:2]-pivot) @ np.array([[c,s],[-s,c]])+pivot
        obj.data = obj.data.copy()
        write(obj,p)
        age(obj,0,(.58,.47,.38),.57,area='Dormer')


def weather(obj):
    shader = age(obj,0,(.70,.60,.55),.46,.46,area='Dormer')
    tree = obj.data.materials[0].node_tree
    link = tree.links.new
    def node(kind,label,x,y):
        item = tree.nodes.new('ShaderNode'+kind)
        item.label = item.name = label
        item.location = shader.location+Vector((x,y))
        return item
    geo = node('NewGeometry','Copper coordinates',-1660,1380)
    base = shader.inputs[0]
    source = base.links[0].from_socket
    for j,(name,scale,tint) in enumerate((
        ('Runoff',(7.8,.68,.7),((.26,.23,.22),(1.18,1.11,.98))),
        ('Oxide',(3.3,3.3,3.3),((.30,.54,.65),(1.34,1.20,1.02))))):
        y = 1630-480*j
        vec = node('VectorMath',name+' scale',-1410,y)
        vec.operation = 'MULTIPLY'
        vec.inputs[1].default_value = scale
        link(geo.outputs['Position'],vec.inputs[0])
        noise = node('TexNoise',name+' grain',-1160,y)
        noise.inputs['Scale'].default_value = 1.
        noise.inputs['Detail'].default_value = 6.
        noise.inputs['Roughness'].default_value = .64
        link(vec.outputs[0],noise.inputs['Vector'])
        ramp = node('ValToRGB',name+' range',-900,y)
        for e,t,rgb in zip(ramp.color_ramp.elements,(.32,.64),tint):
            e.position = t
            e.color = (*rgb,1.)
        link(noise.outputs['Fac'],ramp.inputs[0])
        mix = node('MixRGB',name,-560+235*j,y)
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = .84
        link(source,mix.inputs[1])
        link(ramp.outputs[0],mix.inputs[2])
        source = mix.outputs[0]
    link(source,base)


def daylight(town):
    # Raking light inside the reveal separates the jambs from the attic.
    light = bpy.data.lights.new('Dormer · reflected light','AREA')
    light.energy = 11.
    light.shape = 'DISK'
    light.size = .43
    light.color = (1.,.73,.50)
    light.volume_factor = 0.
    obj = bpy.data.objects.new('Dormer · reflected light',light)
    obj.location = (-79.55,-72.43,10.29)
    aim = Vector((-79.22,-71.11,9.71))
    obj.rotation_euler = (aim-obj.location).to_track_quat('-Z','Y').to_euler()
    for s in town.objects[PREFIX+'volets'].users_scene:
        if s.name[:2] in ('01','04','08'):
            s.collection.objects.link(obj)
    glass = town.objects[PREFIX+'vitrailM']
    shader = age(glass,0,(.90,.95,1.),.31,.07,area='Dormer')
    shader.inputs['Emission Color'].default_value = (.68,.73,.91,1.)
    # Vary the transmitted light over the two panes.
    tree = glass.data.materials[0].node_tree
    noise = tree.nodes.new('ShaderNodeTexNoise')
    noise.location = shader.location+Vector((-740,-820))
    noise.inputs['Scale'].default_value = 12.
    noise.inputs['Detail'].default_value = 4.
    flecks = tree.nodes.new('ShaderNodeMapRange')
    flecks.location = shader.location+Vector((-430,-820))
    for key,value in zip(('From Min','From Max','To Min','To Max'),(.34,.66,.065,.47)):
        flecks.inputs[key].default_value = value
    tree.links.new(noise.outputs['Fac'],flecks.inputs['Value'])
    tree.links.new(flecks.outputs[0],shader.inputs['Emission Strength'])


def check_slats(town):
    frame = town.objects[PREFIX+'retourLucarne']
    slats = town.objects[PREFIX+'volets']
    pts = _coords(slats)
    boards = _faces(slats)
    timber = _coords(frame)
    faces = _faces(frame)
    assembly = BVHTree.FromPolygons(pts,boards,all_triangles=True)
    edge = BVHTree.FromPolygons(timber,faces,all_triangles=True)
    seen = {v for i,j in assembly.overlap(edge) for v in boards[i]}
    ok = 0
    for group in _islands(slats.data):
        q = pts[group]
        if np.ptp(q[:,1])<.20:
            continue
        near = set(np.array(group)[q[:,1]>-73.6])
        far = set(group)-near
        if near&seen and far&seen:
            ok += 1
    print('Slats meeting the frame at both ends',ok,flush=True)
    assert ok==24


def verify(town):
    assert town[FLAG]=='CXV'
    check_slats(town)
    panel = town.objects[PREFIX+'patteLucarne']
    iron = town.objects[PREFIX+'ferForgé']
    p = _coords(iron)
    margin = taper(panel,p)-abs(p[:,0]-MID)
    print('Outer seam margin',round(1000*margin.min(),2),'mm',flush=True)
    assert margin.min()>.006 and min(abs(p[:,0]-MID))>.398
    q = _coords(panel)
    f = _faces(panel)
    flat = np.all(abs(q[f,1]-FACE)<.0001,axis=1)
    sheet = BVHTree.FromPolygons(q,f[flat],all_triangles=True)
    triangles = _faces(iron)
    metal = BVHTree.FromPolygons(p,triangles,all_triangles=True)
    hits = {v for i,j in metal.overlap(sheet) for v in triangles[i]}
    sections = list(_islands(iron.data))
    count = sum(bool(set(g)&hits) for g in sections)
    print('Cheek contacts',count,'of',len(sections),flush=True)
    assert count==len(sections)==370
    for key in ('cuivrePatine','toleAncienne'):
        m = town.objects[ROOF+key].data.materials[0]
        assert m.node_tree.nodes['Oxide'].outputs[0].is_linked


def build(town):
    assert town.get('dormer_ladder') and not town.get(FLAG)
    fit(town)
    daylight(town)
    shutters(town)
    for key in ('cuivrePatine','toleAncienne'):
        weather(town.objects[ROOF+key])
    for view in VIEWS:
        street_view(view)
    town[FLAG] = 'CXV'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXV')
