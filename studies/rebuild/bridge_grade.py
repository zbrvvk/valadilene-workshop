"""Fit the rise of the road bridge between the two fixed lamp pairs.

Only the local span changes. Keep the full depth of the spandrels, the
rail height above the paving, and the channel surface. The other crossing
in scene 07 retains the original meshes.
"""
import bpy
import numpy as np
from mathutils import Vector
from bridge import _write
from slope import _coords as _read

OLD = 'CII · Arch · '
DROP = .48
LOOK = ('Two crossings', (12.67072,-6.75099,2.14172), (18.06699,-41.,.9349), 49.125)
RAIL = 'Pont • voûte | fonte'
ROAD = 'Pont • voûte | voiePont'
RELIEF = 'Relief • pont et berges | '
KEYS = ('XVII 08 · Pont du canal • liaisons du garde-corps',
        'Pont • voûte | ', 'Pont • ferronnerie | ', 'Pont • lierre et tentures de mousse | ')
DETAILS = ('pâturages','pin 1','pierre de taille','oxydation','gneiss',
           'fer forgé','couronnement','bruyère','branches','aulne 4','aulne 3','aulne 2','aulne 0')


def _part(name):
    return (name.startswith(KEYS) or
            (name.startswith(RELIEF) and name[len(RELIEF):] in DETAILS) or
            (name.startswith('Pont • falaise | ') and name.split(' | ')[1] in
             ('écorce','mousse','ifPont','aiguilles')) or
            (name.startswith(('Pont • chaussée | ', 'Pont • retour de pierre | ')) and
             name.split(' | ')[1] in ('écorce','rouillePont','mousse','schistePont')))


def _delta(points):
    x,y,z = points.T
    # Abutments are at x = 9.82 and 23.38. Exclude the adjoining banks
    # and the riverbed that share materials with the bridge decoration.
    inside = (abs(y+8.19)<3.12) & (z > -3.0)
    return DROP*np.maximum(0.,1.-((x-16.6)/6.78)**2)*inside


def build(reserve):
    objects = bpy.context.scene.objects
    edits = set()
    for obj in list(objects):
        if not _part(obj.name) or obj.hide_render or not obj.visible_get():
            continue
        p = _read(obj)
        delta = _delta(p)
        if delta.max() < 1.e-5:
            continue
        assert 'arch_source' not in obj
        copy = obj.copy()
        copy.name = OLD+str(len(edits)).zfill(2)
        copy['arch_source'] = obj.name
        reserve.objects.link(copy)
        q = p.copy()
        q[:,2] -= delta
        assert _write(obj,p,q,[])
        edits.add(obj.name)
    bpy.context.view_layer.update()
    print('Road bridge grade:',len(edits),'meshes')
    return edits


def check():
    s = bpy.context.scene
    objects = s.objects
    changed = {}
    for old in objects:
        if not old.name.startswith(OLD):
            continue
        name = old['arch_source']
        assert _part(name)
        p = _read(old)
        # CIV moves vegetation off the channel. Its own check compares
        # the active meshes to these reserved CIII intermediate states.
        current = objects[name]
        if s.get('bank_cover') and name.startswith(RELIEF):
            import bank_cover
            slot = name[len(RELIEF):]
            if slot in bank_cover.SLICES:
                current = objects[bank_cover.OLD+slot]
        q = _read(current)
        assert np.max(abs(p[:,:2]-q[:,:2])) < .00003
        assert np.max(abs(p[:,2]-q[:,2]-_delta(p))) < .00003
        changed[name] = old
    assert len(changed) == 38
    for obj,rise in ((changed[ROAD],1.36),(objects[ROAD],1.36-DROP)):
        p = _read(obj).reshape(78,4,3)
        edge = np.vstack((p[:,0],p[-1,1]))
        assert abs(edge[:,2].max()-edge[:,2].min()-rise)<.001
        assert np.max(abs(edge[[0,-1],2]-.015))<.001
    print('Street bridge: verified vertical offsets in',len(changed),'meshes')


def silhouettes():
    """Compare the upper edge of each model rail with PC readings in pixels.

    Read the edge directly in the 800 by 600 reference raster. The two
    ends and foreground lantern are omitted. Test each side separately.
    """
    s = bpy.context.scene
    old = next(o for o in s.objects if o.get('arch_source') == RAIL)
    for number,side,xs,ys in (
        ('102',-1,[90,120,150,180,220,260,300,350,400],
                  [181,185,195,213,243,288,334,395,460]),
        ('102',1,[360,400,450,500,550,600,650,700],
                 [152,149,151,160,176,198,230,264]),
        ('173',-1,[240,260,280,300,320,340,360],
                  [365,353,346,347,352,366,381]),
    ):
        cam, = [o for o in s.objects if o.type == 'CAMERA' and o.name.startswith(number+' ·')]
        tr,br,bl,tl = cam.data.view_frame(scene=s)
        inv = np.asarray(cam.matrix_basis.inverted())
        errors = []
        for obj in (old,s.objects[RAIL]):
            p = _read(obj)
            q = p@inv[:3,:3].T+inv[:3,3]
            assert q[:,2].max() < 0
            image = q[:,:2]*(tl.z/q[:,2:])
            image = (image-[tl.x,tl.y])*[800/(tr.x-tl.x),600/(bl.y-tl.y)]
            edges = np.array([edge.vertices[:] for edge in obj.data.edges])
            keep = np.all((p[edges,1]+8.19)*side>0,axis=1)
            a,b = image[edges[keep]].transpose(1,0,2)
            samples = []
            for x in xs:
                ok = ((a[:,0] <= x) != (b[:,0] <= x))
                u,v = a[ok],b[ok]
                samples.append(np.min(u[:,1]+(x-u[:,0])*(v[:,1]-u[:,1])/(v[:,0]-u[:,0])))
            errors.append(np.mean(abs(np.array(samples)-ys)))
        print(number,'rail',side,'mean vertical error (px)',np.round(errors,2))
        assert errors[1] < errors[0]-10
