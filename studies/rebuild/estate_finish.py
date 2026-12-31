"""Match the six unclassified Workbench surfaces to their neighbours.

The two orthographic cameras use OBJECT colours. Cycles uses material
nodes instead. Keep the geometry and the material datablocks untouched.
"""
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from estate import GROUND

FLAG = 'estate_overviews'
SOURCES = {
    **{name:'Labyrinthe • lierre | mousseM' for name in GROUND[:3]},
    GROUND[3]:'Passerelle • rive ouest | herbeV',
    'Manor · side path':'Sol.001',
    'Manor · garden cobbles':'Manoir • allée | pavageM',
}


def verify(town):
    assert town[FLAG]=='CVIII'
    plans = [s for s in bpy.data.scenes if s.name[:2] in ('05','06')]
    assert len(plans)==2
    for scene in plans:
        assert scene.render.engine=='BLENDER_WORKBENCH'
        assert scene.display.shading.color_type=='OBJECT'
        for name,source in SOURCES.items():
            obj = town.objects[name]
            assert scene.objects[name]==obj
            assert tuple(obj.color)==tuple(town.objects[source].color)!=(1.,1.,1.,1.)
    print('Map colours: six linked surfaces in both Workbench scenes')


def build(town):
    assert town.name.startswith('01 ') and town.get('estate_walks') and FLAG not in town
    for name,source in SOURCES.items():
        obj = town.objects[name]
        assert tuple(obj.color)==(1.,1.,1.,1.),name
        # Colour changes must be confined to the linked overviews and
        # solid viewport. Reject an unexpected material dependency.
        for material in obj.data.materials:
            if material and material.use_nodes:
                for node in material.node_tree.nodes:
                    assert node.type!='GROUP'
                    if node.type=='OBJECT_INFO':
                        assert not node.outputs['Color'].is_linked
        obj.color = town.objects[source].color
    town[FLAG] = 'CVIII'
    verify(town)


if __name__=='__main__':
    name, = sys.argv[sys.argv.index('--')+1:]
    path = Path(name).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Use background mode and an unused .blend destination')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CVIII')
