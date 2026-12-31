"""Make the upper fountain bowl continuous without disturbing the figure.

The six original strips keep their outside contour. The inner shoulder
moves in and up, so a wider band of stone catches the light in 062.
"""
import sys
from pathlib import Path
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_study import street_view
from station_name import age, write
from turn import _coords, _faces

FLAG = 'upper_basin'
STONE = 'Cour • Vasque | marbre'
WATER = 'Cour • Vasque | eauC'
RINGS = 'Cour • Vasque • rides | eauC'
CENTER = np.array([-14.,-40.4])
LOW, TOP = 1.27868,1.29956
VIEWS = (
    ('Bowl in profile',(-16.49,-38.46,1.57),(-14.,-40.40,1.27),48.),
    ('Water and bronze',(-15.76,-40.52,2.78),(-14.,-40.40,1.36),40.),
)


def profile(obj):
    """Join adjacent strips and close the annulus below the water."""
    p = _coords(obj)
    radius = np.linalg.norm(p[:,:2]-CENTER,axis=1)
    rings = [(.3168,.8798),(.6343,.9691),(.8892,1.1484),(.9662,1.2988),
             (.9648,1.4004),(.81,1.1836),(.486,1.0108)]
    labels = np.full(len(p),-1)
    for index,(r,z) in enumerate(rings):
        labels[(abs(radius-r)<.00015)&(abs(p[:,2]-z)<.00015)] = index
    assert np.bincount(labels[labels>=0]).tolist()==[160,320,320,320,320,320,160]
    obj.data = obj.data.copy()
    mesh = obj.data
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        selected = [v for v in bm.verts if labels[v.index]>=0]
        # Existing UVs are stored per loop, so the seam can stay split
        # in texture space after the shared positions have been welded.
        shoulder = labels==5
        p[shoulder,:2] = CENTER+(p[shoulder,:2]-CENTER)*(.661/.810)
        p[shoulder,2] = 1.273
        inv = obj.matrix_basis.inverted()
        for v in selected:
            v.co = inv @ Vector(p[v.index])
        bmesh.ops.remove_doubles(bm,verts=selected,dist=.00001)

        def ring(r,z):
            level = []
            for v in bm.verts:
                w = obj.matrix_basis @ v.co
                x,y = w.x-CENTER[0],w.y-CENTER[1]
                if abs(w.z-z)<.00015 and abs(np.hypot(x,y)-r)<.00015:
                    level.append((np.arctan2(y,x)%(2*np.pi),v))
            assert len(level)==80, (r,z,len(level))
            return [v for _,v in sorted(level,key=lambda item:item[0])]

        bottom = ring(*rings[0])
        inner = ring(*rings[-1])
        # The two seam vertices can straddle zero in angle.
        offset = min(range(80),key=lambda k:(inner[k].co-bottom[0].co).length)
        inner = inner[offset:]+inner[:offset]
        for i in range(80):
            j = (i+1)%80
            bm.faces.new((bottom[i],bottom[j],inner[j],inner[i]))
        # This mesh also carries the plinth and bronze seat. Do not weld
        # either of those to the bowl, even at shared elevations.
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        bm.normal_update()
        bm.to_mesh(mesh)
    finally:
        bm.free()
    mesh.update()


def water(obj):
    p = _coords(obj)
    assert p.shape==(192,3)
    radius = np.linalg.norm(p[:,:2]-CENTER,axis=1)
    assert abs(radius-.87624).max()<.0002
    high = p[:,2]>1.29
    assert high.sum()==96
    # The water penetrates the shoulder by a few mm. A sloped side
    # prevents a sparkling crack at grazing angles.
    p[:,:2] = CENTER+(p[:,:2]-CENTER)*(np.where(high,.730,.680)/radius)[:,None]
    obj.data = obj.data.copy()
    write(obj,p)
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        for f in bm.faces:
            f.smooth = False
        bm.to_mesh(obj.data)
    finally:
        bm.free()
    obj.data.update()


def verify(town):
    assert town[FLAG]=='CXII'
    bowl, liquid = town.objects[STONE],town.objects[WATER]
    for obj in (bowl,liquid):
        bm = bmesh.new()
        try:
            bm.from_mesh(obj.data)
            assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
            assert bm.calc_volume(signed=True)>0, obj.name
        finally:
            bm.free()
    assert len(bowl.data.vertices)==1408
    assert len(liquid.data.polygons)==380
    p = _coords(liquid)
    # The existing ripples must still lie on the smaller surface.
    ripple = _coords(town.objects[RINGS])
    radii = np.linalg.norm(ripple[:,:2]-CENTER,axis=1)
    top = p[p[:,2]>TOP-.00001]
    inner = np.linalg.norm(top[:,:2]-CENTER,axis=1).min()*np.cos(np.pi/96)
    assert len(radii)>0 and radii.max()<inner and abs(ripple[:,2]-TOP).max()<.002
    print('Ripples: vertices',len(radii),'minimum radial margin (mm)',round((inner-radii.max())*1000,1))
    f = p[_faces(liquid)]
    normals = np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
    up,down = f[:,:,2].min(1)>TOP-.00001,f[:,:,2].max(1)<LOW+.00001
    assert up.sum()==down.sum()==94
    assert np.all(normals[up,2]>0) and np.all(normals[down,2]<0)
    stone = BVHTree.FromPolygons(_coords(bowl),_faces(bowl),all_triangles=True)
    surface = BVHTree.FromPolygons(p,_faces(liquid),all_triangles=True)
    hits = []
    for i in range(320):
        angle = (i+.5)*np.pi/160
        ray = Vector((np.cos(angle),np.sin(angle),0.))
        origin = Vector((*CENTER,TOP-.0001))+ray*.52
        a = stone.ray_cast(origin,ray,.32)[3]
        b = surface.ray_cast(origin,ray,.32)[3]
        assert a is not None and b is not None and 0 < b-a < .008,(i,a,b)
        hits.append(b-a)
    print('Bowl: closed stone and water meshes, 320 waterline checks, overlap in mm',
          round(min(hits)*1000,2),round(max(hits)*1000,2))


def build(town):
    assert town.get('garden_grille')=='CXI' and FLAG not in town
    profile(town.objects[STONE])
    water(town.objects[WATER])
    for key in (WATER,RINGS):
        shader = age(town.objects[key],0,(.74,.89,.93),.28,area='Court')
        shader.inputs['Specular IOR Level'].default_value = .36
    for part in ('dalle moussue','ardoise','arase mouillée'):
        shader = age(town.objects['Bancs et parterres • '+part],0,(.68,.70,.68),.68,area='Court')
        shader.inputs['Specular IOR Level'].default_value = .21
    for key in (STONE,'Cour • Vasque | font','Bassin • pierre de taille'):
        age(town.objects[key],0,(.83,.80,.73),.46,area='Court')
    for view in VIEWS:
        street_view(view)
    town[FLAG] = 'CXII'
    bpy.context.view_layer.update()
    verify(town)


if __name__=='__main__':
    path = Path(sys.argv[sys.argv.index('--')+1]).absolute()
    if not bpy.app.background or path.suffix!='.blend' or path.exists() or path.is_symlink():
        raise ValueError('Choose a new .blend path and run in background mode')
    build(bpy.context.scene)
    if 'FINISHED' not in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True):
        raise RuntimeError('Could not save CXII')
