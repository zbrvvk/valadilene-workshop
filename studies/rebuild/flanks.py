"""Finish the outcrops visible from the two ends of the church road.

The low rocks at the bend had kept the old flat rock and moss slots while
the cut around them acquired a continuous stone shader. Reuse the neighbouring
finish. Keep the cut and the mound exactly where the tree checks put them.
"""
from pathlib import Path
import sys

import bpy
import bmesh
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from slope import STONE
from turn import _coords

BEND = 'East approach · road cut'
MOUND = 'Church verge · earth'
GLASS = 'Réverbère • 61.007'
ORIGINAL = 'CV · Unfinished · '
FINISH = {BEND: STONE, MOUND: 'Climb · lichen on slate', GLASS: 'Climb · storm glass'}


def build(town):
    assert town.get('climb_study') and not town.get('road_flanks')
    reserve = bpy.data.collections['Reserve · Earlier street']
    assert reserve.hide_viewport and reserve.hide_render
    for key, material in FINISH.items():
        obj = town.objects[key]
        old = obj.copy()
        old.name = ORIGINAL+key
        reserve.objects.link(old)
        obj.data = obj.data.copy()
        mesh = obj.data
        mesh.materials.clear()
        mesh.materials.append(bpy.data.materials[material])
        for face in mesh.polygons:
            face.material_index = 0
            if key != GLASS:
                # Keep the buried cap flat. Smooth only the exposed triangles.
                face.use_smooth = len(face.vertices)==3
        mesh.update()
    town['road_flanks'] = 'CVI · Road cut and church verge'
    bpy.context.view_layer.update()


def check(town):
    for key, material in FINISH.items():
        obj, old = town.objects[key],town.objects[ORIGINAL+key]
        assert obj.visible_get() and not old.visible_get()
        assert obj.data != old.data and not obj.modifiers
        assert np.array_equal(_coords(obj),_coords(old))
        assert [m.name for m in obj.data.materials]==[material]
        assert all(a.material_index==0 and tuple(a.vertices)==tuple(b.vertices)
                   for a,b in zip(obj.data.polygons,old.data.polygons,strict=True))
        if key==GLASS:
            continue
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
            assert bm.calc_volume(signed=True)>0.
        finally:
            bm.free()
        assert all(f.use_smooth==(len(f.vertices)==3) for f in obj.data.polygons)
        print('Roadside finish:',key,len(obj.data.vertices),'fixed vertices,',
              sum(f.use_smooth for f in obj.data.polygons),'smooth triangles')
    print('Verge and gate now share the same storm glass.')


if __name__=='__main__':
    target, = sys.argv[sys.argv.index('--')+1:]
    dest = Path(target).absolute()
    if not bpy.app.background or dest.suffix!='.blend' or dest.exists() or dest.is_symlink():
        raise ValueError('Use background mode and a new .blend output file')
    scene = bpy.context.scene
    if not scene.name.startswith('01 ') or not scene.get('climb_study','').startswith('CV ·'):
        raise ValueError('Start with CV open in scene 01')
    build(scene)
    check(scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True):
        raise RuntimeError('Could not save CVI')
