import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ring.py').read())
P=plaster('pl',(.80,.795,.785));P2=plaster('pw',(.80,.797,.79),.12)
bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(P2)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,7,0),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(P2)
box('slab',(.1,.7,.45),(4.6,3.6,.9),P,math.radians(-8))
H=.9+RI+T
sg=ring('signet',A.get('sf','silver'));sg.location=(.80,-.02,H);sg.rotation_euler=(0,0,math.radians(float(A.get('rz',-50))))
mn=ring('minimal',A.get('mf','black'));mn.location=(-.86,.62,H);mn.rotation_euler=(0,0,math.radians(float(A.get('rz2',-50))))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.86,.92,1,1);bg.inputs[1].default_value=float(A.get('amb',.38))

N=w.node_tree.nodes;L=w.node_tree.links;out=next(n for n in N if n.type=='OUTPUT_WORLD')
g=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Generated'],sp.inputs[0]);cr=N.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='EASE'
e=cr.color_ramp.elements;e[0].position=.0;e[0].color=(.03,.03,.032,1);e[1].position=.62;e[1].color=(1.1,1.1,1.12,1);k=e.new(.28);k.color=(.10,.10,.105,1);k=e.new(.40);k.color=(.75,.76,.78,1)
L.new(sp.outputs['Z'],cr.inputs[0]);b2=N.new('ShaderNodeBackground');L.new(cr.outputs[0],b2.inputs[0]);b2.inputs[1].default_value=.9
lp=N.new('ShaderNodeLightPath');ms=N.new('ShaderNodeMixShader');L.new(lp.outputs['Is Glossy Ray'],ms.inputs[0]);L.new(bg.outputs[0],ms.inputs[1]);L.new(b2.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],out.inputs[0])
fm=bpy.data.materials.new('flag');fm.use_nodes=True;pb=next(n for n in fm.node_tree.nodes if n.type=='BSDF_PRINCIPLED');pb.inputs['Base Color'].default_value=(.01,.01,.01,1);pb.inputs['Specular IOR Level'].default_value=0
def flag(loc,to,sz):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc);o=bpy.context.object;o.scale=(*sz,1);o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.data.materials.append(fm)
    o.visible_camera=o.visible_diffuse=o.visible_shadow=False
flag((5.5,-2.2,2.2),(.6,0,2),(1.1,5));flag((-3.6,-5,1.6),(-.4,0,2),(1.0,5))
sun=bpy.data.lights.new('s','SUN');sun.energy=float(A.get('sun',3.6));sun.angle=math.radians(2.2);sun.color=(1,.955,.90);so=bpy.data.objects.new('s',sun);S.collection.objects.link(so)
D=Vector((.62,.55,-.62)).normalized();so.rotation_euler=D.to_track_quat('-Z','Y').to_euler()
area((-4.5,-3,5),(0,0,1.3),(3,4),120)          # window softbox
area((4.5,-1.5,2.6),(0,0,1.6),(.8,4),35)        # edge strip
# window bars that cast the soft daylight shadow
gb=bpy.data.materials.new('g');gx=float(A.get('gob',0))
U=D.orthogonal().normalized();Vv=D.cross(U)
def bar(c,L_,W_,ang):
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.scale=(L_,W_,1);q=D.to_track_quat('-Z','Y');o.rotation_euler=(q.to_matrix()@__import__('mathutils').Matrix.Rotation(ang,3,'Z')).to_euler();o.location=Vector((0,0,1.4))-D*9+q@Vector((c[0],c[1],0));o.visible_camera=False;o.visible_glossy=False;return o
G=[bar((gx,3.0),20,3.2,.12),bar((gx,-3.4),20,3.0,.12),bar((gx+1.75,0),.22,14,.12),bar((gx-2.1,0),.22,14,.12)]
cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);S.collection.objects.link(co);S.camera=co;cam.lens=85;cam.sensor_width=24;cam.sensor_fit='HORIZONTAL'
co.location=(0,-14.4,9.5);tg=Vector((0.0,.25,1.75));co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
cam.dof.use_dof=True;cam.dof.focus_distance=(Vector(sg.location)+Vector((-.3,.0,.3))-co.location).length;cam.dof.aperture_fstop=float(A.get('f',3.2))*.1*10/10
S.render.engine='CYCLES';C=S.cycles;C.samples=int(A.get('spp',48));C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=8;C.adaptive_threshold=.03;C.caustics_reflective=True;C.blur_glossy=.5;C.sample_clamp_indirect=6
S.render.resolution_x,S.render.resolution_y=1080,1920;S.render.resolution_percentage=int(A.get('pc',50))
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=float(A.get('ev',.55))
S.render.filepath=os.path.abspath(A.get('out','t.png'))
if __name__=='__main__' and 'norender' not in A: bpy.ops.render.render(write_still=True)
