"""Test the shared walk from the far lamp pair to the church doors.

Use the same 48 cm strip as approach.check. Probe actual visible meshes
including vegetation, overhead branches, the open gate and the stair rails.
Finite ray samples cannot certify the full volume between the probes.
"""
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import approach
from check_station import trace
from turn import _coords

def walk():
    scene = bpy.context.scene
    course = _coords(scene.objects['Beffroi • lacets | Paves'])[:440].reshape(88,5,3)[::-1,2]
    for label, rows in list(approach._traces(scene))[:2]:
        coords = rows.reshape(-1,2)
        x = coords[:,0]
        base = np.interp(x,course[:,0],course[:,2],left=0.,right=0.)
        base += np.clip((x-92.72)/2.8,0,1)*.91
        lines = []
        for offset in (.35, 1.1, 1.83):
            points = np.column_stack((coords,base+offset)).reshape(*rows.shape[:2],3)
            lines.append(np.stack((points[:-1],points[1:]),axis=2).reshape(-1,2,3))
        lines = np.concatenate(lines)
        z, names = trace(coords, lines, base+1.85, np.r_[coords.min(0),-.18],
                         np.r_[coords.max(0),5.1])
        diff = z-base
        step = np.abs(np.diff(z.reshape(rows.shape[:2]),axis=0)).max()
        print(label, len(coords), 'down,',len(lines),'along, height range and largest step',
              np.round([z.min(),z.max(),step],4), flush=True)
        for i in (diff.argmin(),diff.argmax()):
            print(coords[i],diff[i],names[i],flush=True)
        assert -.29 < diff.min() and diff.max() < .29 and step < .21

if __name__=='__main__':
    walk()
