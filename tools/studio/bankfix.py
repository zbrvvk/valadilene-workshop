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
module=runpy.run_path('tools/studio/stone.py')
module['apply'](s)
module['tuck'](s)
code=runpy.run_path('tools/stills.py')
for k in args[3:]:
    spec=dict(code['RECIPES']['canal'])
    spec['based_on']=k
    code['RECIPES']['canal']=spec
    sys.argv=['stills','--','canal',str(out/f'cycles{k}.jpg'),'--width',args[1],'--samples',args[2]]
    code['main']()
