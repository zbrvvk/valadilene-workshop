import bpy,sys,runpy
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
from collections import Counter
s=bpy.context.scene
cams={o.name[:3]:o for o in s.objects if o.type=='CAMERA'}
args=sys.argv[sys.argv.index('--')+1:]
out=Path('proofs').resolve()
out.mkdir(exist_ok=True)
def points(n):
    obj=s.objects['Pont • '+n]
    return np.array([obj.matrix_world@v.co for v in obj.data.vertices])
def project(p,k):
    pt=world_to_camera_view(s,cams[k],Vector(p))
    return (round(pt.x*800,1),round((1-pt.y)*600,1)) if pt.z>0 else None

if args[-1]=='102':
    for n in ('voûte | voiePont','voûte | pavéPont','ferronnerie | fonte','ferronnerie | ferrurePont','voûte | fonte','voûte | ferrurePont'):
        pts=points(n)
        print('PANEL',n,np.round(pts[:8],3).tolist())
        if 'voie' in n: print('PANEL',n,np.round(pts[153:162],4).tolist(),len(set(map(tuple,pts))))
    lamp=points('réverbères | lampePont')
    for corner in [lamp[(lamp[:,0]<34 if i else lamp[:,0]>34)&(lamp[:,1]<-8.19 if j else lamp[:,1]>-8.19)] for i in range(2) for j in range(2)]:
        p=np.mean(corner,axis=0)
        print('LAMP',p.round(3).tolist(),*[str(k)+' '+str((project(p,k),project([*p[:2],0.015],k))) for k in args[-1:]+['101','173']])
    for n in ('chaussée | mousse','chaussée | écorce','chaussée | rouillePont'):
        a=points(n).reshape(-1,3,3)
        print('SPECKLE',n,'sizes cm',np.round(np.percentile(np.linalg.norm(a[:,1]-a[:,0],axis=1)*100,[0,50,100]),3).tolist(),'position',np.round(a[0],3).tolist())
    for name in ['ferronnerie | fonte','ferronnerie | ferrurePont','voûte | fonte','voûte | ferrurePont','voûte | pavéPont']:
        pts=points(name)
        for side in [-1,1]:
            keep=(pts[:,1]+8.19)*side>2
            row=[]
            for x in np.linspace(27.22,40.78,9):
                strip=pts[keep&(abs(pts[:,0]-x)<0.20)]
                if len(strip):row.append(strip[strip[:,2].argmax()])
            print('TOP',name,side,np.round(row,3).tolist())
            if name in ('ferronnerie | ferrurePont','voûte | pavéPont'):
                for k in ('101','102','173'):print('PROJ',k,name,side,[project(p,k) for p in row])
code=runpy.run_path('tools/stills.py')
for k in args[3:]:
    spec=dict(code['RECIPES']['canal'])
    spec['based_on']=k
    code['RECIPES']['canal']=spec
    sys.argv=['stills','--','canal',str(out/f'cycles{k}.jpg'),'--width',args[1],'--samples',args[2]]
    code['main']()
