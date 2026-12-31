"""Small castings on the paired lamps of the church road.

The two shades, posts and feet are the existing workshop meshes. Dimensions
of the rolled ends and collars are inferred from the silhouette in 179.
"""
from math import cos, sin, tau

import bmesh
import numpy as np

from approach import _mesh
from lamps import LEFT, RIGHT
from turn import _coords

NAME = 'Climb · cast collars and scrolls'
SIDES = 10


def castings(objects):
    vertices, faces = [], []

    def sweep(centres, radii):
        centres = np.array(centres)
        tangent = np.gradient(centres, axis=0)
        tangent /= np.linalg.norm(tangent,axis=1)[:,None]
        normal = np.cross(tangent, [1.,0.,0.])
        assert np.min(np.linalg.norm(normal,axis=1)) > .999
        start = len(vertices)
        for j,(centre,n,radius) in enumerate(zip(centres,normal,radii,strict=True)):
            for k in range(SIDES):
                a = k*tau/SIDES
                vertices.append(centre+radius*(np.array([cos(a),0,0])+sin(a)*n))
            if j:
                for k in range(SIDES):
                    a = start+(j-1)*SIDES+k
                    b = start+(j-1)*SIDES+(k+1)%SIDES
                    faces.append((a,b,b+SIDES,a+SIDES))
        faces.append(tuple(reversed(range(start,start+SIDES))))
        faces.append(tuple(range(len(vertices)-SIDES,len(vertices))))

    def lathe(point, profile, scale):
        sweep([point+[0,0,z*scale] for z,_ in profile], [r*scale for _,r in profile])

    for key in (RIGHT[0],LEFT+'944_0',LEFT+'944_1'):
        for part in _coords(objects[key]).reshape(-1,208,3):
            foot,tip = part[:24].reshape(2,12,3).mean(1)
            h = tip[2]-foot[2]
            lathe(foot,[(.178,.033),(.188,.043),(.20,.043),(.211,.025),(.222,.021)],h)
            lathe(tip,[(-.113,.014),(-.104,.025),(-.095,.026),(-.081,.017),
                       (-.072,.025),(-.065,.019),(-.06,.011)],h)
            for head in part[48:].reshape(2,80,3):
                top = head[head[:,2]>head[:,2].max()-.001].mean(0)
                lathe(top,[(-.012,.014),(.001,.012),(.006,.015),(.016,.011),(.037,.002)],h)
                side = np.sign(top[1]-tip[1])
                # Outer sweep returns towards the metal support below each pane.
                points = [(0,-.087),(.022,-.078),(.043,-.061)]
                for a in np.linspace(-1.95,3.6,24):
                    r = .035-(a+1.95)*.004
                    points.append((.071+r*cos(a),-.022+r*sin(a)))
                sweep([tip+[0,side*y*h,z*h] for y,z in points],
                      np.linspace(.008,.004,len(points))*h)
    return np.array(vertices),faces


def build(objects):
    anchor = objects[RIGHT[0]]
    points,faces = castings(objects)
    item = _mesh(NAME,anchor,points,faces,anchor.data.materials[0])
    for face in item.data.polygons:
        face.use_smooth = len(face.vertices)==4
    item.data.update()


def check(objects):
    item = objects[NAME]
    points,faces = castings(objects)
    assert np.max(abs(_coords(item)-points))<.00002
    assert len(item.data.polygons)==len(faces)
    bm = bmesh.new()
    try:
        bm.from_mesh(item.data)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert min(f.calc_area() for f in bm.faces)>1.e-9
        assert bm.calc_volume(signed=True)>0
    finally:
        bm.free()
    print('Climb iron: four lights with paired scrolls and finials,',len(faces),'faces')
