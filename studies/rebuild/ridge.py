"""Use the existing painted ridge in the church skyline scene.

After the church turn, the three ordinary terrain shells pass between
camera 179 and its dedicated horizon. They have a different mist treatment.
Keep their meshes, materials, transforms and links to all scenes intact.
"""
import bpy
from mathutils.bvhtree import BVHTree


RIDGE = '179 · Гребень за колокольней'
SHELLS = ('Crête 1', 'Crête 2', 'Crête 3')
GROUP = 'Valley · general skyline'


def _layers(node, coll):
    if node.collection == coll:
        yield node
    for child in node.children:
        yield from _layers(child, coll)


def _scene(code):
    scene, = (s for s in bpy.data.scenes if s.name.startswith(code+' '))
    return scene


def _visibility():
    # Inactive view layers can retain stale object lists until evaluation.
    # Read the actual collection links and exclusions instead.
    def included(node):
        if node.exclude or node.collection.hide_render:
            return set()
        names = {n for n in (*SHELLS, RIDGE) if n in node.collection.objects}
        for child in node.children:
            names.update(included(child))
        return names

    return {(s.name, layer.name): included(layer.layer_collection)
            for s in bpy.data.scenes for layer in s.view_layers}


def check():
    sky = _scene('04')
    group = bpy.data.collections[GROUP]
    assert set(group.objects.keys()) == set(SHELLS)
    for s in bpy.data.scenes:
        for layer in s.view_layers:
            for branch in _layers(layer.layer_collection, group):
                assert branch.exclude == (s == sky)
    for (scene, layer), visible in _visibility().items():
        if scene == sky.name:
            assert visible == {RIDGE}, (scene, layer, visible)
        elif scene[:2] in ('01', '05', '06', '08'):
            assert visible == set(SHELLS), (scene, layer, visible)
    # Trace strips of the dedicated horizon itself, from just below the
    # crest to the foreground hills on either side of the belfry.
    obj = sky.objects[RIDGE]
    cam = sky.camera
    assert cam.name.startswith('179 ') and obj.pass_index == 179
    assert not obj.parent and not cam.parent and not obj.hide_render
    tree = BVHTree.FromPolygons([obj.matrix_basis @ v.co for v in obj.data.vertices],
                                [tuple(f.vertices) for f in obj.data.polygons])
    eye = cam.matrix_basis.translation
    basis = cam.matrix_basis.to_3x3().normalized()
    frame = cam.data.view_frame(scene=sky)
    count = 0
    for x, start, end in ((45, 45, 183), (65, 45, 184), (160, 62, 185),
                          (400, 65, 217), (500, 45, 218)):
        top = frame[3].lerp(frame[0], (x+.5)/768)
        for y in range(start, end+1):
            ray = basis @ (top + (frame[2]-frame[3])*((y+.5)/576))
            hit = tree.ray_cast(eye, ray.normalized(), cam.data.clip_end)[0]
            if hit is None:
                raise ValueError(('Gap in the church ridge', x, y))
            count += 1
    print('Church skyline: special ridge in scene 04,', count, 'profile rays')


def build():
    town, sky = _scene('01'), _scene('04')
    shells = [town.objects[n] for n in SHELLS]
    before = _visibility()
    assert GROUP not in bpy.data.collections
    # Nest the ordinary ridges beneath their current town collection.
    # The independent surface links used by the two maps stay unchanged.
    shared = set(town.collection.children_recursive) & set(sky.collection.children_recursive)
    parent, = [c for c in shared if all(obj.name in c.objects for obj in shells)]
    group = bpy.data.collections.new(GROUP)
    parent.children.link(group)
    for obj in shells:
        group.objects.link(obj)
        parent.objects.unlink(obj)
    for layer in sky.view_layers:
        branch, = _layers(layer.layer_collection, group)
        branch.exclude = True
    bpy.context.view_layer.update()
    expected = {key: value-set(SHELLS) if key[0] == sky.name else value
                for key, value in before.items()}
    assert _visibility() == expected
    check()
    return set()
