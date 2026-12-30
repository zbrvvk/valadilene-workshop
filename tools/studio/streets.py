"""Study the street surfaces in views 145 and 146 without moving the streets."""
import bpy

def street_material(mat, kind):
    tree=mat.node_tree
    tree.nodes.clear()
    def make(kind,x,y):
        a=tree.nodes.new('ShaderNode'+kind)
        a.location=(x,y)
        return a
    def connect(a,output,b,socket):
        tree.links.new(a.outputs[output],b.inputs[socket])
    pos=make('NewGeometry',-1200,0)
    def noise(freq,y,detail=5.0):
        n=make('TexNoise',-955,y)
        n.inputs['Scale'].default_value=freq
        n.inputs['Roughness'].default_value=0.68
        n.inputs['Detail'].default_value=detail
        n.inputs['Distortion'].default_value=0.19
        connect(pos,'Position',n,'Vector')
        return n
    wet=noise(0.55,600)
    soil=noise(5.2,260)
    sand=noise(74,-110,3.8)
    pits=noise(27,-510,2.4)
    def mix(a,b,f,y,x=-630):
        node=make('MixRGB',x,y)
        node.inputs[0].default_value=f
        connect(a,0,node,1)
        connect(b,0,node,2)
        return node
    palette={
        'road':[(0.015,0.012,0.010),(0.06,0.047,0.035),(0.14,0.117,0.091),(0.29,0.25,0.193)],
        'kerb':[(0.055,0.045,0.042),(0.094,0.083,0.07),(0.159,0.14,0.119),(0.25,0.242,0.21)],
        'pave':[(0.037,0.030,0.026),(0.067,0.054,0.048),(0.128,0.106,0.084),(0.21,0.19,0.16)],
        'water':[(0.012,0.011,0.009),(0.019,0.017,0.015),(0.022,0.021,0.020),(0.035,0.032,0.032)]
    }[kind]
    base=mix(soil,sand,0.64,100)
    tone=mix(wet,base,0.81,410,-415)
    ramp=make('ValToRGB',-190,475)
    connect(tone,0,ramp,0)
    stops=ramp.color_ramp.elements
    stops[0].position,stops[1].position=0.30,0.70
    stops.new(0.47)
    stops.new(0.56)
    for i,swatch in enumerate(palette):
        stops[i].color=(*swatch,1)
    relief=mix(pits,sand,0.56,-290)
    bump=make('Bump',-90,-150)
    bump.inputs['Strength'].default_value=0.71 if kind=='road' else 0.45
    bump.inputs['Distance'].default_value={'road':0.028,'pave':0.012,'kerb':0.012,'water':0.0007}[kind]
    connect(relief,0,bump,'Height')
    matp=make('BsdfPrincipled',250,400)
    connect(bump,0,matp,'Normal')
    connect(ramp,0,matp,'Base Color')
    if kind=='water':
        matp.inputs['Roughness'].default_value=0.065
        matp.inputs['IOR'].default_value=1.334
    else:
        remap=make('MapRange',-390,810)
        remap.inputs[1].default_value=0.37
        remap.inputs[2].default_value=0.66
        remap.inputs[3].default_value=0.21 if kind=='road' else 0.42
        remap.inputs[4].default_value=0.74
        connect(wet,0,remap,0)
        connect(remap,0,matp,'Roughness')
    connect(matp,0,make('OutputMaterial',555,395),'Surface')

def finish_street(scene):
    key=scene.camera.name[:3]
    assert key in ('145','146')
    suffix='.001' if key=='146' else ''
    for label in ('road','water','kerb','pave'):
        material=bpy.data.materials[label+suffix]
        assert all(obj.name.startswith(key) for obj in bpy.data.objects if obj.type=='MESH' and material in obj.data.materials[:])
        street_material(material,label)
    for obj in scene.objects:
        if obj.type=='LIGHT' and obj.data.type=='SUN':
            obj.data.angle=0.13
            obj.data.energy*=0.90
    scene.view_settings.exposure=0.42
    scene.view_settings.look='AgX - Medium High Contrast'
