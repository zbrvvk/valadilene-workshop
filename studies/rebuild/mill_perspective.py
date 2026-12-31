"""Check the approach to the mill without moving the court or either lamp."""
from math import cos, radians, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_study import street_view
from court import AFTER
from gallery_rays import first_hit
from station_name import age

FOG = 'LXXX · Brume au fil de l’eau'
FLAG = 'mill_perspective'
LABEL = 'Between the lamps'
LIGHTS = ('LXXXIII · Свет у колеса', 'LXXXIV · Солнце у колеса',
          'LXXXIII · Просвет слева', 'LXXXIII · Поперёк моста', 'LXXXIII · Низкий туман')
EYE = (-14.96, -38.11, 1.59)
A, B = radians(5), radians(-1.3)
SHIFT = (.302, .059)
AXIS = Vector((cos(A)*cos(B), sin(A)*cos(B), sin(B)))
VIEWS = ((LABEL, EYE, tuple(Vector(EYE)+10*AXIS), 26.),)


def river(town):
    obj = town.objects[FOG]
    mat = obj.data.materials[0].copy()
    obj.data.materials[0] = mat
    for name in ('To Min', 'To Max'):
        mat.node_tree.nodes['Map Range'].inputs[name].default_value *= .27
    for key in LIGHTS:
        lamp = town.objects[key]
        lamp.data = lamp.data.copy()
        lamp.data.energy *= .26


def planting(town):
    for key in ("Chemin de l'usine | herbeS", "Chemin de l'usine | herbeC",
                'Passerelle • rive ouest | herbeV', 'Cour • Parterres | herbeS',
                'Cour • Parterres | herbeC'):
        obj = town.objects[key]
        # The first slot uses a procedural texture. The moss and meadow
        # use absolute linear RGB values, so they need separate palettes.
        colours = ((.28,.30,.37), (.018,.023,.018), (.048,.059,.039))
        for i in range(len(obj.data.materials)):
            sh = age(obj,i,colours[i],.82,area='Watercourse')
            sh.inputs['Specular IOR Level'].default_value = .13


def viewpoint():
    scene, = (s for s in bpy.data.scenes if s.name.startswith('08 '))
    return scene.objects['Street · '+LABEL]


def verify(town):
    assert town[FLAG]=='CXIII'
    mat = town.objects[FOG].data.materials[0]
    ramp = mat.node_tree.nodes['Map Range']
    for key, expected in zip(('To Min','To Max'),(.026,.0016)):
        assert abs(ramp.inputs[key].default_value-.27*expected)<1e-6
    cam = viewpoint()
    assert abs(cam.data.shift_x-SHIFT[0])+abs(cam.data.shift_y-SHIFT[1])<1e-6
    deps = bpy.context.evaluated_depsgraph_get()
    for x,y in AFTER[2:4]:
        for h in (.28,1.20,1.95):
            point = Vector((x,y,h))
            ray = (point-Vector(EYE)).normalized()
            name = first_hit(town,deps,Vector(EYE)+ray*cam.data.clip_start,ray)
            local = cam.matrix_basis.inverted() @ point
            d = -local.z
            tr,br,bl,tl = cam.data.view_frame(scene=town)
            plane = local * (-tl.z/d)
            u = (plane.x-bl.x)/(tr.x-bl.x)
            v = (plane.y-bl.y)/(tl.y-bl.y)
            print('Mill lamp',round(800*u),round(600*(1-v)),h,name,flush=True)
            assert 0<u<1 and 0<v<1 and d>0
            assert 'Réverbères' in name or name.startswith('Candélabres • ')


def build(town):
    assert town.get('upper_basin') and not town.get(FLAG)
    river(town)
    planting(town)
    street_view(VIEWS[0])
    cam = viewpoint()
    cam.data.shift_x,cam.data.shift_y = SHIFT
    cam.data.dof.use_dof = False
    town[FLAG] = 'CXIII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXIII')
