# ring.py : Cavaier signet + minimal ring, real-proportion models and scene. 1 unit = 10 mm
import bpy,bmesh,math,sys,os
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__))
A=dict(a.split('=') for a in sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else {}
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
RI,T,W=.95,.115,.42
def outline(kind,n=360):
    ro=RI+T
    if kind=='minimal': return [(2*math.pi*i/n,ro) for i in range(n)]
    cx,cz=.80,1.13; rc=math.hypot(cx,cz); ac=math.atan2(cz,cx); at=ac-math.acos(ro/rc)
    out=[]
    for i in range(n): out.append(2*math.pi*i/n)
    out=[a for a in out if min(abs(a-ac),abs(a-(math.pi-ac)))>.009]+[ac,math.pi-ac]; out.sort(); r=[]
    for a in out:
        b=a if a<=math.pi/2 or a>3*math.pi/2 else math.pi-a   # mirror to right half
        if b<-math.pi: b+=2*math.pi
        if b>math.pi: b-=2*math.pi
        if ac-1e-6<=a<=math.pi-ac+1e-6: q=cz/math.sin(a)
        elif at<b<ac: q=ro/math.cos(b-at)
        else: q=ro
        r.append((a,q))
    return r
def metal(name,fin):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;P=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    col,ro,me,sp={'silver':((.74,.74,.75),.06,1,.5),'gold':((.91,.665,.285),.07,1,.5),'black':((.004,.004,.0045),.06,0,.42),'matte':((.018,.018,.019),.42,0,.5)}[fin]
    P.inputs['Metallic'].default_value=me;P.inputs['Specular IOR Level'].default_value=sp
    if fin=='black': P.inputs['Coat Weight'].default_value=0;P.inputs['Coat Roughness'].default_value=.05
    tc=N.new('ShaderNodeTexCoord');no=N.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=9;no.inputs['Detail'].default_value=6
    mr=N.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=ro*.75;mr.inputs['To Max'].default_value=ro*1.35
    L.new(tc.outputs['Object'],no.inputs['Vector']);L.new(no.outputs['Fac'],mr.inputs['Value'])
    im=N.new('ShaderNodeTexImage');im.image=bpy.data.images.load(HERE+'/mask.png');im.image.colorspace_settings.name='Non-Color';im.extension='CLIP'
    uv=N.new('ShaderNodeUVMap');uv.uv_map='UV';L.new(uv.outputs['UV'],im.inputs['Vector'])
    mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs['A'].default_value=(*col,1);mx.inputs['B'].default_value=(*[c*.22 if me else c*6 for c in col],1)
    L.new(im.outputs['Color'],mx.inputs['Factor']);L.new(mx.outputs['Result'],P.inputs['Base Color'])
    ad=N.new('ShaderNodeMath');ad.operation='MULTIPLY_ADD';ad.inputs[1].default_value=.4;L.new(im.outputs['Color'],ad.inputs[0]);L.new(mr.outputs['Result'],ad.inputs[2]);L.new(ad.outputs[0],P.inputs['Roughness'])
    bp=N.new('ShaderNodeBump');bp.invert=True;bp.inputs['Distance'].default_value=.01;bp.inputs['Strength'].default_value=.6;L.new(im.outputs['Color'],bp.inputs['Height']);L.new(bp.outputs['Normal'],P.inputs['Normal'])
    return m
def ring(kind,fin):
    o=outline(kind);n=len(o);bm=bmesh.new();V=[]
    for a,r in o:
        c,s=math.cos(a),math.sin(a);V.append([bm.verts.new((c*q,y,s*q)) for q,y in((RI,-W/2),(r,-W/2),(r,W/2),(RI,W/2))])
    uv=bm.loops.layers.uv.new('UV')
    for i in range(n):
        p,q=V[i],V[(i+1)%n]
        for k in range(4):
            f=bm.faces.new((p[k],p[(k+1)%4],q[(k+1)%4],q[k]));f.smooth=True
            for l in f.loops:
                l[uv].uv=(-5,-5)
                if k==3:   # inside: engraving centred at the lower left
                    v=l.vert.co;a=math.atan2(v.z,v.x);d=(a-math.radians(float(A.get('eng',-118)))+math.pi)%(2*math.pi)-math.pi
                    H=.42*.62; wid=H*2400/420; l[uv].uv=(.5+d*RI/wid*float(A.get('ef',1)),.5+v.y/H*float(A.get('ef',1)))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(kind);bm.to_mesh(me);bm.free();ob=bpy.data.objects.new(kind,me);S.collection.objects.link(ob);me.materials.append(metal(kind+fin,fin))
    b=ob.modifiers.new('b','BEVEL');b.width=.013;b.segments=4;b.limit_method='ANGLE';b.angle_limit=math.radians(25);b.harden_normals=True
    return ob
def plaster(name,c,bump=.25):
    m=bpy.data.materials.new(name);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;P=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    P.inputs['Roughness'].default_value=.82;tc=N.new('ShaderNodeTexCoord')
    a=N.new('ShaderNodeTexNoise');a.inputs['Scale'].default_value=2.2;a.inputs['Detail'].default_value=8
    b=N.new('ShaderNodeTexNoise');b.inputs['Scale'].default_value=38;b.inputs['Detail'].default_value=8
    for t in(a,b):L.new(tc.outputs['Object'],t.inputs['Vector'])
    r=N.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=.93;r.inputs['To Max'].default_value=1.05;L.new(a.outputs['Fac'],r.inputs['Value'])
    mu=N.new('ShaderNodeVectorMath');mu.operation='SCALE';mu.inputs[0].default_value=c;L.new(r.outputs['Result'],mu.inputs['Scale']);L.new(mu.outputs[0],P.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;L.new(b.outputs['Fac'],bp.inputs['Height']);L.new(bp.outputs['Normal'],P.inputs['Normal']);return m
def box(name,loc,size,mat,rot=0,bev=.035):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=(0,0,rot));o=bpy.context.object;o.name=name;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False)
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=5
    for f in o.data.polygons:f.use_smooth=True
    b.harden_normals=True;o.data.materials.append(mat);return o
def area(loc,to,size,e,c=(1,1,1),cam=False):
    l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size,l.size_y=size;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);S.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=cam;return o
