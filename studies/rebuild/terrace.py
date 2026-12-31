"""Bring the station terrace of the release rebuild up to the workshop joint.

The earlier mesh has nine zero-width sections beyond the two ends and a
short section immediately west of the stairs. Keep its unedited mesh in
reserve. Neither the step widths nor the clear opening should change.
"""
import bpy
import bmesh
import numpy as np

from slope import _coords

NAME = 'Parvis • terrasse | kerbS'
BEFORE = 'Earlier terrace · original'
STAIRS = 'Parvis • perron | roadS'


def retained(points, edge):
    blocks = points.reshape(37,8,3)
    collapsed = np.flatnonzero(np.ptp(blocks[:,:,0],axis=1)<.00001)
    assert collapsed.tolist()==[0,1,2,3,4,5,26,27,28]
    assert np.max(abs(blocks[collapsed[:6],:,0]-2.))<.0001
    assert np.max(abs(blocks[collapsed[6:],:,0]+57.))<.0001
    assert abs(edge+40.049)<.0001
    keep = np.delete(blocks,collapsed,axis=0)
    end = keep[13]
    ids = abs(end[:,0]+40.191)<.0001
    assert ids.sum()==4
    # The workshop copy leaves a 3 mm joint against the outside of the stair.
    end[ids,0] = edge-.003
    return keep.reshape(-1,3),collapsed


def build(town, reserve):
    obj = town.objects[NAME]
    if len(obj.data.vertices)==224:
        return
    assert len(obj.data.vertices)==296 and BEFORE not in town.objects
    old = obj.copy()
    old.name = BEFORE
    reserve.objects.link(old)
    obj.data = obj.data.copy()
    points,indices = retained(_coords(old),_coords(town.objects[STAIRS])[:,0].min())
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bm.verts.ensure_lookup_table()
        scrap = [bm.verts[8*i+j] for i in indices for j in range(8)]
        assert all(v.link_edges and all(e.other_vert(v) in scrap for e in v.link_edges)
                   for v in scrap)
        bmesh.ops.delete(bm,geom=scrap,context='VERTS')
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    inv = np.linalg.inv(np.array(obj.matrix_basis))
    for i in np.flatnonzero(np.abs(_coords(obj)[:,0]-points[:,0])>.05):
        obj.data.vertices[int(i)].co = inv[:3,:3]@points[i]+inv[:3,3]
    obj.data.update()
    bpy.context.view_layer.update()


def check(town):
    objects = town.objects
    edge = _coords(objects[STAIRS])[:,0].min()
    p = _coords(objects[NAME])
    if BEFORE in objects:
        expected,_ = retained(_coords(objects[BEFORE]),edge)
        assert np.max(abs(expected-p))<.00003
    widths = np.ptp(p.reshape(28,8,3)[:,:,0],axis=1)
    assert np.min(widths)>.008
    left = p[p[:,0]<edge,0].max()
    assert abs(edge-left-.003)<.0001
    print('Station terrace: 28 solid sections, joint (mm)',round((edge-left)*1000,2))
