"""Compare projected street sections with marked curb lines in 058 and 173.

Standalone Python 3, no Blender installation required. Use CXXIV camera data
and proposed profiles straight from the source. Distances in metres. Pixels
start at the upper left of an 800 by 600 frame. This is a fit diagnostic.
"""
import ast
from pathlib import Path
from statistics import mean


# x, far and near edges. The right edge slopes in the source image.
BAKERY = ((50,511,591),(144,511,592),(325,508,589),(465,503,585),
          (591,498,580),(756,491,574))
# x and top of the right curb at the approach.
CANAL = ((440,428),(500,436),(590,451),(700,463),(775,476))
OLD = ((-29.89,-40.,4.157),
       ((.99999094,.00008817,.00424910),
        (-.00425001,.02074531,.99977577),
        (0.,-.99978477,.02074550)),1553.92351,409.66,317.792,24.15)


def studies():
    source = Path(__file__).with_name('street_scale.py')
    for statement in ast.parse(source.read_text(encoding='utf-8')).body:
        if isinstance(statement,ast.Assign) and statement.targets[0].id=='CAMERAS':
            return [row[1:] for row in ast.literal_eval(statement.value)]
    raise ValueError('Missing street cameras')


def project(camera,point):
    eye,axes,f,u,v,clip = camera
    a,b,c = [sum((p-q)*r for p,q,r in zip(point,eye,column))
             for column in zip(*axes)]
    if c<=clip:
        raise ValueError('Point behind near plane')
    return u+f*a/c,v+f*b/c


def ordinate(camera,profile,x,lo,hi):
    """Intersect a projected monotone curb segment with image column x."""
    a,b = (project(camera,profile(s))[0] for s in (lo,hi))
    assert min(a,b)<=x<=max(a,b)
    for _ in range(40):
        mid = (lo+hi)*.5
        if (project(camera,profile(mid))[0]<x)==(a<b):
            lo = mid
        else:
            hi = mid
    return project(camera,profile((lo+hi)*.5))[1]


def across(camera):
    def height(u,y):
        return ordinate(camera,lambda x:(x,y,0.),u,-44.,-16.)
    return [height(u,-13.043)-height(u,-3.401)-(near-far)
            for u,far,near in BAKERY]


def approach(camera,after):
    def curb(x):
        t = max(0.,min(1.,(x+1.)/10.18))
        y = -12.98+2.03*t*t*(3-2*t) if after else -10.95
        return x,y,.16
    return [ordinate(camera,curb,u,1.2,9.17)-v for u,v in CANAL]


def main():
    bakery,canal = studies()
    for label,before,after in (('058 gap',across(OLD),across(bakery)),
                               ('173 curb',approach(canal,False),approach(canal,True))):
        print(label,'at 800 x 600')
        for tag,values in (('before',before),('after',after)):
            print(tag,'signed vertical residuals',*[round(v,1) for v in values],
                  'mean absolute',round(mean(map(abs,values)),2))
        assert mean(map(abs,after))<mean(map(abs,before))


if __name__=='__main__':
    main()
