"""Join the estate checks to the linked town plan. Start on scene 01 in CVI."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import estate_stone, terrace
from climb_study import street_view

FLAG = 'estate_walks'
RESERVE = 'Reserve · Earlier street'
VIEWS = (
    ('Garden fork',(-16.18,-40.4,1.64),(-30,-40.4,1.0),23.),
    ('Fountain from the garden',(-24.34,-40.4,1.63),(-13.97,-40.4,1.40),30.),
    ('From the park',(-44.72,-48.92,1.71),(-37.88,-80.10,4.55),31.),
    ('Manor lane',(-50.64,-50.27,1.74),(-75.65,-56.69,3.),33.),
    ('Station to the fountain',(-38.61,-73.7,1.70),(-20.55,-51.0,1.54),30.),
)

# The far path disappears in 064 and the door is veiled in 068 and 069.
# Leave a height gradient. The density factors are artistic estimates.
MIST = (
    ('LXXX · Vapeur au fond de la cour', .27),
    ('LXXXI · Brume du parc', .34),
)


def mist(town, reserve, edit):
    for key,scale in MIST:
        obj = town.objects[key]
        label = estate_stone.OLD+key
        if edit:
            assert label not in bpy.data.objects and len(obj.data.materials)==1
            old = obj.copy()
            old.name = label
            reserve.objects.link(old)
            obj.data = obj.data.copy()
            mat = obj.data.materials[0].copy()
            mat.name = 'Estate · '+key.split(' · ')[1]
            obj.data.materials[0] = mat
        old = town.objects[label]
        mat = obj.data.materials[0]
        ref = old.data.materials[0]
        assert mat!=ref and obj.matrix_basis==old.matrix_basis
        for socket in ('To Min','To Max'):
            baseline = ref.node_tree.nodes['Map Range'].inputs[socket]
            target = mat.node_tree.nodes['Map Range'].inputs[socket]
            assert not baseline.is_linked and not target.is_linked
            if edit:
                target.default_value = baseline.default_value*scale
            assert abs(target.default_value-baseline.default_value*scale)<1.e-7


# Only actual ground meshes are added. Keep the field grass, volume boxes
# and decorative rain out of Workbench. The alley shares one mesh with
# its grass blades, so its complete surface is included.
GROUND = (
    'Labyrinthe • prairie | mousseM',
    'Labyrinthe • croisements | mousseM',
    'Labyrinthe • allée | mousseM',
    'Passerelle • rive ouest | cobble',
)


def ground(town,edit):
    from mathutils import Vector
    import numpy as np
    shared = bpy.data.collections['Map · Shared town surfaces']
    for name in GROUND:
        obj = town.objects[name]
        assert obj.visible_get() and not obj.hide_render and obj.visible_camera
        if edit and name not in shared.objects:
            shared.objects.link(obj)
        assert shared.objects.get(name)==obj
    if edit:
        bpy.context.view_layer.update()
        return
    for s in bpy.data.scenes:
        if s.name[:2] in ('05','06'):
            for name in (*GROUND,*estate_stone.PARTS,*estate_stone.CAPS):
                assert s.objects.get(name)==town.objects[name],(s.name,name)
    # Sample the two legs where the surface between individual slates was
    # missing from the plan. The turns meet at (-35.2, -40.4).
    from mathutils.bvhtree import BVHTree
    trees = [BVHTree.FromObject(town.objects[name],bpy.context.evaluated_depsgraph_get())
             for name in GROUND[:3]]
    matrices = [town.objects[n].matrix_world.copy() for n in GROUND[:3]]
    points = [(x,-40.4) for x in np.linspace(-25.,-35.2,103)]
    points += [(-35.2,y) for y in np.linspace(-40.5,-43.7,33)]
    for x,y in points:
        heights = []
        for tree,mat in zip(trees,matrices,strict=True):
            inv = mat.inverted()
            hit = tree.ray_cast(inv@Vector((x,y,1)),inv.to_3x3()@Vector((0,0,-1)))[0]
            if hit is not None:
                heights.append((mat@hit).z)
        assert heights and -.06<max(heights)<.1,(x,y,heights)
    print('Garden turn:',len(points),'ground samples, same objects on both maps')


def build(town):
    assert town.name.startswith('01 ') and town.get('road_flanks') and FLAG not in town
    reserve = bpy.data.collections[RESERVE]
    assert reserve.hide_viewport and reserve.hide_render
    ground(town,True)
    terrace.build(town,reserve)
    estate_stone.build(town,reserve)
    mist(town,reserve,True)
    for view in VIEWS:
        street_view(view)
    town[FLAG] = 'CVII · Estate and plan'
    bpy.context.view_layer.update()


def check(town):
    assert town[FLAG].startswith('CVII')
    ground(town,False)
    terrace.check(town)
    estate_stone.check(town)
    mist(town,bpy.data.collections[RESERVE],False)
    for name in estate_stone.PARTS:
        obj = town.objects[name]
        for scene in bpy.data.scenes:
            if scene.name[:2] in ('04','08'):
                assert scene.objects.get(name)==obj, (scene.name,name)


if __name__=='__main__':
    target, = sys.argv[sys.argv.index('--')+1:]
    dest = Path(target).absolute()
    if not bpy.app.background or dest.suffix!='.blend' or dest.exists() or dest.is_symlink():
        raise ValueError('Use Blender background mode and a fresh output file')
    town = bpy.context.scene
    build(town)
    check(town)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True):
        raise RuntimeError('Could not save CVII')
