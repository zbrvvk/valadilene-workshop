"""Walk from the notary and hotel across Grand-Rue through the open gate.

Use the full swing of the single moving leaf in 186. Keep the closed
view in 01 and both maps. The fixed leaf is shared by all of them.
"""
import bpy
import numpy as np

from layout import BLOCKS
from check_station import trace

LEAF = 'Street · one open leaf'
PLANTS = ('X 03 · Rue • herbes du caniveau, rives et mousses',)
PAVEMENT = (-6., -2.66)
BEFORE = (-13.25, -15.6)
BEYOND = (-14.03, -17.87)
WALKS = (
    ('Notary', ((-56., 1.37), (-56., -.35), (-56., -2.66))),
    ('Bakery', ((-56., -2.66), PAVEMENT)),
    ('Hotel', ((-6., 6.24), PAVEMENT)),
    ('Crossing', (PAVEMENT, (-13.25, -12.), BEFORE)),
    ('Doorway', (BEFORE, BEYOND)),
    ('Garden', (BEYOND, (-14., -18.9), (-14., -38.1))),
)


def _find(layer, group):
    if layer.collection == group:
        yield layer
    for child in layer.children:
        yield from _find(child, group)


def build(street):
    closed, ajar, opened = [bpy.data.collections[BLOCKS[i]] for i in (54,55,62)]
    assert not closed.hide_render and ajar.hide_render and opened.hide_render
    assert len(opened.objects) == 10
    local = bpy.data.collections.new(LEAF)
    street.collection.children.link(local)
    for piece in opened.objects:
        local.objects.link(piece)
    for view in street.view_layers:
        branch, = _find(view.layer_collection, closed)
        branch.exclude = True
    street['gate'] = 'Open left leaf (186). For the closed gate use scene 01 (061).'


def _paths():
    strips, lines = [], []
    for label, path in WALKS:
        for a,b in zip(path,path[1:]):
            d = np.subtract(b,a)
            length = np.linalg.norm(d)
            normal = np.array((-d[1],d[0]))/length
            tight = label == 'Doorway'
            pitch = .009 if tight else .037
            width = .32
            samples = np.linspace(a,b,1+int(np.ceil(length/pitch)))
            offsets = np.linspace(-width,width,33 if tight else 9)
            band = samples[:,None,:]+offsets[None,:,None]*normal
            strips.append((label,band))
            if label == 'Notary' and a[1] > 0:
                floor = [.8, 0.]
            else:
                floor = [0.,0.]
            rises = np.linspace(.09,1.88,61) if tight else [.255,.57,1.,1.4,1.76]
            for rise in rises:
                levels = np.array(floor)[:,None]+rise
                z = np.broadcast_to(levels,(2,len(offsets)))
                lines.extend(np.dstack((band[[0,-1]],z)).transpose(1,0,2))
    return strips, np.asarray(lines)


def _walk():
    strips, lines = _paths()
    coords = np.concatenate([strip.reshape(-1,2) for _,strip in strips])
    upper = np.full(len(coords),1.98)
    stairs = (coords[:,0] < -55) & (coords[:,1] > -.35)
    upper[stairs] += np.interp(coords[stairs,1],[-.35,1.37],[0,.8])
    z, names = trace(coords, lines, upper, (-57,-39,-.2), (-5,6.8,2.82), PLANTS)
    start = 0
    for label, strip in strips:
        size = strip.shape[0]*strip.shape[1]
        h = z[start:start+size].reshape(strip.shape[:2])
        who = names[start:start+size].reshape(h.shape)
        start += size
        low, high = (-.11, .84 if label == 'Notary' else .19)
        if h.min() < low or h.max() > high:
            i,j = np.argwhere((h<low)|(h>high))[0]
            raise ValueError((label, strip[i,j], h[i,j], who[i,j]))
        step = np.max(np.abs(np.diff(h,axis=0)))
        if step > .195:
            raise ValueError((label, step))
        print(label, size, 'surface probes, max change (m)', round(step,4))
    print('Grand-Rue:',len(z),'surface points and',len(lines),'clearance rays through 186')


def check():
    window = bpy.context.window
    town = window.scene
    street, = [s for s in bpy.data.scenes if s.name.startswith('08 ')]
    poses = [bpy.data.collections[BLOCKS[i]] for i in (54,55,62)]
    assert set(street.collection.children[LEAF].objects) == set(poses[2].objects)
    try:
        for scene, active in ((town,0),(street,2)):
            window.scene = scene
            bpy.context.view_layer.update()
            for j,pose in enumerate(poses):
                assert all(obj.visible_get() == (j == active) for obj in pose.objects)
            assert scene.objects['Battant 1 | panel'].visible_get()
        _walk()
    finally:
        window.scene = town
        bpy.context.view_layer.update()
