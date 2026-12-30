"""Bare tree opposite the sacristy steps. Branch routes are estimated."""
import math
import random

from mathutils import Vector


def build(objs):
    from approach import _mesh
    rng = random.Random(163031)
    root = Vector((108.82,-19.77,0))
    wood = objs['Chapelle • allée orientale | tronc']
    moss = objs['Pont • chemin des sources | mousse'] if 'Pont • chemin des sources | mousse' in objs else objs['Chapelle • allée orientale | Lichen']
    verts, polygons, layers = [], [], []

    def tube(nodes, sides, samples=3):
        points, sizes = [], []
        # Catmull-Rom centre line with linear taper at each fork.
        for i,(s,t) in enumerate(zip(nodes,nodes[1:])):
            a,b,c,d = [Vector(nodes[j][:3]) for j in
                       (max(0,i-1),i,i+1,min(len(nodes)-1,i+2))]
            for j in range(samples):
                x = j/samples
                points.append(root+(2*b+(c-a)*x+(2*a-5*b+4*c-d)*x*x+
                                    (3*b-3*c+d-a)*x*x*x)*.5)
                sizes.append((1-x)*s[3]+x*t[3])
        points.append(root+Vector(nodes[-1][:3]))
        sizes.append(nodes[-1][3])
        start = len(verts)
        direction = (points[1]-points[0]).normalized()
        right = direction.orthogonal().normalized()
        angles = [math.tau*j/sides for j in range(sides)]
        phase = rng.uniform(0, math.tau)
        relief = [rng.uniform(.91,1.11) for _ in angles]
        for i,(p,radius) in enumerate(zip(points,sizes,strict=True)):
            direction = (points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
            right = (right-direction*right.dot(direction)).normalized()
            other = direction.cross(right)
            k = len(verts)
            for j,a in enumerate(angles):
                t = a+.19*math.sin(phase+i*.21)
                ray = right*math.cos(t)+other*math.sin(t)
                bump = .067*math.sin(a*4+i*.12)+.033*math.cos(7*a+i*.37)
                verts.append(tuple(p+ray*radius*(relief[j]+bump)))
                if i:
                    u,v = k+j,k+(j+1)%sides
                    polygons.append((u-sides,v-sides,v,u))
                    layers.append(int(radius>.055 and ray.z>.42 and
                                      math.sin(3*a+phase+i*.37)>.08))
        polygons.extend((tuple(range(start+sides-1,start-1,-1)),
                         tuple(range(k,k+sides))))
        layers.extend((0,0))

    # Base, main fork, reaching limbs and the lower broken bough.
    lines = [
        [(0,0,-.22,.59),(0,0,.15,.45),(-.07,-.08,.62,.37),
         (-.12,-.18,1.39,.339),(-.08,-.27,1.99,.286),(.05,.02,2.75,.28),
         (.20,.11,3.19,.222),(.43,-.21,4.1,.158),(.44,-.43,4.88,.116),
         (.06,-.48,5.74,.067),(-.2,-.34,6.36,.008)],
        [(-.11,-.19,1.52,.215),(-.09,-.06,2.02,.251),(.02,.52,2.54,.214),
         (-.14,1.08,2.97,.17),(-.4,1.79,3.29,.124),(-.71,2.5,3.18,.099),
         (-1.24,3.12,2.87,.064),(-1.55,3.57,2.7,.006)],
        [(-.14,1.08,2.97,.134),(.18,1.66,3.25,.106),(.8,1.94,3.44,.086),
         (1.35,2.3,3.1,.046),(1.72,2.62,2.87,.005)],
        [(.02,.52,2.54,.112),(-.7,1.1,2.93,.098),(-1.4,1.65,3.10,.072),
         (-2.07,1.79,2.92,.057),(-2.54,2.22,2.42,.005)],
        [(-.08,-.27,1.99,.15),(-.64,-.35,2.4,.125),(-1.03,.21,3.39,.103),
         (-1.62,.36,4.07,.081),(-2.39,.43,4.5,.042),(-3.1,.94,4.67,.008)],
        [(.20,.11,3.19,.158),(.04,.78,3.87,.123),(.04,1.49,4.53,.082),
         (-.24,2.23,4.91,.048),(-.19,2.99,4.86,.007)],
        [(.05,.02,2.75,.133),(.36,-.66,3.30,.106),(.8,-1.1,3.57,.081),
         (1.31,-1.38,3.59,.055),(1.91,-1.63,3.42,.004)],
        [(.43,-.21,4.1,.142),(.94,.37,4.58,.112),(1.38,.69,4.76,.079),
         (1.91,.81,4.96,.035),(2.27,1.3,5.18,.005)],
        [(-.12,-.18,1.39,.141),(-.58,-.22,1.75,.103),(-.97,-.41,1.83,.074),
         (-1.32,-.45,1.70,.046),(-1.45,-.4,1.45,.015)],
    ]
    for j,path in enumerate(lines):
        tube(path, 20 if j == 0 else 12)
        for k,node in enumerate(path[1:-1]):
            if node[2]<2.4:
                continue
            p = Vector(node[:3])
            heading = (Vector(path[k+2][:3])-p).normalized()
            for sign in (-1,1):
                side = heading.orthogonal().normalized()*sign
                scale = min(.8, 9*node[-1])
                vel = (side*.65+heading*.46+Vector((0,0,rng.uniform(-.67,.65))))*scale
                sprig = []
                q = p.copy()
                for a in range(5):
                    q.z = max(2.32,q.z)
                    q.y = min(3.96,q.y)
                    sprig.append((*q,min(.043,node[-1]*.4)*(1-.235*a)))
                    vel += Vector(tuple(rng.uniform(-.14,.14) for _ in range(3)))
                    q += .31*vel
                tube(sprig,7,2)
                for a in (1,3):
                    q = Vector(sprig[a][:3])
                    delta = (Vector(sprig[a+1][:3])-q)*.8
                    delta += Vector(tuple(rng.uniform(-.14,.14) for _ in range(3)))
                    end = q+delta*2
                    end.z = max(end.z,2.25)
                    end.y = min(end.y,3.96)
                    tube([(*q,.012),(*(q+delta),.008),(*end,.0018)],5,1)
    for j in range(9):
        a = j*math.tau/9
        x,y = math.cos(a),math.sin(a)
        length = rng.uniform(.62,.84)
        tube([(.10*x,.10*y,.62,.17),(.35*x,.35*y,.28,.14),
              (length*.76*x,length*.76*y,.072,.116),
              (length*x,length*y,-.18,.04)],9)
    tree = _mesh('Sacristy · parish tree', wood, verts, polygons, wood.data.materials[0])
    tree.data.materials.append(moss.data.materials[0])
    for face,slot in zip(tree.data.polygons,layers,strict=True):
        face.material_index = slot
        face.use_smooth = len(face.vertices)==4
    tree.data.update()
