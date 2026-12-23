import bpy,sys,math,random,bmesh
from mathutils import Vector,Matrix
from PIL import Image,ImageDraw
random.seed(7); which=sys.argv[1]; SAM=int(sys.argv[2]) if len(sys.argv)>2 else 24
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=SAM;s.cycles.use_denoising=True;s.view_settings.view_transform='Standard'
col=s.collection
def mat(n,c,rough=.5,metal=0,emit=0,noise=0,scale=5,bump=0,stretch=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(c,c,c,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(1,1,1,1);b.inputs['Emission Strength'].default_value=emit
    if noise or bump:
        co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch or (1,1,1)
        nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=scale;nz.inputs['Detail'].default_value=8
        t.links.new(co.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],nz.inputs['Vector'])
        if noise:
            r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7
            lo,hi=max(0,c-noise),c+noise;r.color_ramp.elements[0].color=(lo,lo,lo,1);r.color_ramp.elements[1].color=(hi,hi,hi,1)
            t.links.new(nz.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color'])
        if bump:
            u=t.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.03
            t.links.new(nz.outputs[0],u.inputs['Height']);t.links.new(u.outputs[0],b.inputs['Normal'])
    return m
WHITE=mat('white',.75,.45);GLASS=mat('glass',.008,.08);LED=mat('led',1,.5,0,5);DIM=mat('dim',.03,.4)
WOOD=mat('wood',.16,.7,noise=.09,scale=3,bump=.25,stretch=(.6,6,6));METAL=mat('metal',.35,.42,1,noise=.15,scale=4)
GOLD=mat('gold',.85,.25,1,bump=.4,scale=6);FELT=mat('felt',.09,.95,noise=.03,scale=6,bump=.3);BAND=mat('band',.02,.6);CLOTH=mat('cloth',.2,.9,noise=.09,scale=.7)
def put(o,m,parent=None,smooth=True):
    if o.name not in col.objects: col.objects.link(o)
    if m: o.data.materials.clear();o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    if parent:o.parent=parent
    return o
def prim(op,m,parent=None,smooth=False,**k):
    getattr(bpy.ops.mesh,op)(**k);return put(bpy.context.object,m,parent,smooth)
def poly(pts,depth,m,parent,loc,bevel=0):
    """a flat shape in x,z standing with its face to -y"""
    cu=bpy.data.curves.new('p','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
    for q,(x,z) in zip(sp.points,pts):q.co=(x,z,0,1)
    sp.use_cyclic_u=True;cu.extrude=depth/2;cu.bevel_depth=bevel;cu.bevel_resolution=3
    o=bpy.data.objects.new('p',cu);col.objects.link(o);cu.materials.append(m);o.rotation_euler=(math.pi/2,0,0);o.location=loc;o.parent=parent;return o
def rrect(w,h,r,n=10):
    P=[]
    for cx,cz,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1):
            t=math.radians(a+90*i/n);P.append((cx+r*math.cos(t),cz+r*math.sin(t)))
    return P
def lathe(prof,m,parent=None,n=64):
    me=bpy.data.meshes.new('l');v=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for r,z in prof for i in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    me.from_pydata(v,[],f);return put(bpy.data.objects.new('l',me),m,parent)
FONT={'-':'00000 00000 00000 00000 00000 00000 00000','a':'00000 00000 00000 10000 01000 00111 00000','b':'00000 00000 00000 00000 00000 11111 00000','c':'00000 00000 00000 00001 00010 11100 00000','G':"01110 10001 10000 10111 10001 10001 01110",'O':"01110 10001 10001 10001 10001 10001 01110",'L':"10000 10000 10000 10000 10000 10000 11111",
'D':"11110 10001 10001 10001 10001 10001 11110",'!':"00100 00100 00100 00100 00100 00000 00100",'H':"10001 10001 10001 11111 10001 10001 10001",
'W':"10001 10001 10001 10101 10101 11011 10001",'Y':"10001 10001 01010 00100 00100 00100 00100"}
def mark1(word):
    e=bpy.data.objects.new('mark1',None);col.objects.link(e);K=.01
    T=Matrix.Rotation(math.pi/2,4,'X')
    for f,off in (('m1-bottom.stl',(-94,0,-93)),('m1-top.stl',(-91.7,33.6,-93))):
        bpy.ops.wm.stl_import(filepath=f);o=bpy.context.selected_objects[0]
        o.data.transform(Matrix.Scale(K,4)@T@Matrix.Translation(off));put(o,WHITE,e,False);o.data.shade_auto_smooth() if hasattr(o.data,'shade_auto_smooth') else None
    # y-up in the drawing is z here; feet at 0
    import ezdxf,numpy as np
    d=ezdxf.readfile('m1-front.dxf')
    sp=max((np.array([list(x)[:2] for x in q.flattening(.2)]) for q in d.modelspace() if q.dxftype()=='SPLINE'),key=len)
    F=-(172-93)*K;cz=.388
    poly([((x-82.2)*K,(z-28.7)*K) for x,z in sp[:-1:4]],.02,GLASS,e,(0,F,cz))
    F-=.0135
    for sx in (-.58,.58):
        for i in range(12):
            a=2*math.pi*(i+.5)/12;prim('primitive_uv_sphere_add',LED,e,True,radius=.026,location=(sx+.135*math.cos(a),F,cz+.135*math.sin(a)),scale=(1,.15,1))
    on={(li*6+c+1,r) for li,ch in enumerate(word) for r,row in enumerate(FONT[ch].split()) for c in range(5) if row[c]=='1'}
    for c in range(32):
        for r in range(8):
            prim('primitive_cylinder_add',LED if (c,r) in on else DIM,e,False,vertices=10,radius=.0092,depth=.004,location=((c-15.5)*.0245,F,cz+(3.5-r)*.0245),rotation=(math.pi/2,0,0))
    prim('primitive_cylinder_add',WHITE,e,True,vertices=48,radius=.135,depth=.12,location=(0,-.41,.80)) # knob
    for sx in (-.885,.885): prim('primitive_cylinder_add',WHITE,e,False,vertices=40,radius=.1,depth=.02,location=(sx,.0,.4),rotation=(0,math.pi/2,0))
    return e
def face():
    im=Image.new('L',(1600,960),0);d=ImageDraw.Draw(im)
    for x in (520,1080): d.ellipse((x-130,170,x+130,470),fill=235);d.ellipse((x-60,250,x+60,400),fill=10);d.ellipse((x+5,265,x+45,305),fill=235)
    top=lambda t:610-45*math.sin(min(1,t*2.2)*math.pi)*(t<.4545)+0
    for sg in (-1,1): # a handlebar moustache: thick by the nose, thin and turned up at the ends
        P=[];Q=[]
        for i in range(61):
            t=i/60;x=800+sg*t*470;mid=600+95*math.sin(t*1.05*math.pi)-t**5*165;w=(62*(1-t)**.75+5)*(.55+.45*min(1,t*5))
            P.append((x,mid-w));Q.append((x,mid+w))
        d.polygon(P+Q[::-1],fill=235)
    im.convert('RGB').save('/tmp/face.png')
def mark2():
    face();e=bpy.data.objects.new('mark2',None);col.objects.link(e)
    # a tapered body with ribs
    n=0;prof=rrect(1.24,1.30,.15,8);me=bpy.data.meshes.new('b');v=[];f=[];N=len(prof);L=44
    for j in range(L*2):
        y=-.5+1.05*(j//2+(j%2)*.72)/L;k=1-.10*max(0,(y+.5)/1.05)+(.0 if (j//1)%4<2 else -.018)
        v+=[(x*k,y,.66+z*k) for x,z in prof]
    f=[(j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N) for j in range(L*2-1) for i in range(N)]+[tuple(range(N))]+[tuple(reversed(range((L*2-1)*N,L*2*N)))]
    me.from_pydata(v,[],f);put(bpy.data.objects.new('b',me),WHITE,e,False)
    poly(rrect(1.29,.92,.13),.17,WHITE,e,(0,-.58,.93),.012)
    poly(rrect(1.23,.86,.10),.02,GLASS,e,(0,-.68,.93))
    prim('primitive_cylinder_add',WHITE,e,False,vertices=32,radius=.045,depth=.02,location=(0,-.695,1.30),rotation=(math.pi/2,0,0))
    m=bpy.data.materials.new('scr');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load('/tmp/face.png')
    b.inputs['Base Color'].default_value=(0,0,0,1);b.inputs['Roughness'].default_value=.1;t.links.new(i.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.6
    prim('primitive_plane_add',m,e,False,size=1,location=(0,-.693,.90),rotation=(math.pi/2,0,0));bpy.context.object.scale=(1.0,.60,1)
    poly(rrect(1.12,.42,.08),.06,WHITE,e,(0,-.50,.26),.01)
    for r in range(9):
        for c in range(30): prim('primitive_cylinder_add',BAND,e,False,vertices=8,radius=.0095,depth=.01,location=((c-14.5)*.034+(r%2)*.017,-.541,.12+r*.034),rotation=(math.pi/2,0,0))
    return e
def hat():
    h=lathe([(.0,.50),(.10,.47),(.22,.50),(.33,.49),(.40,.42),(.43,.25),(.455,.05),(.47,.0),(.62,-.02),(.80,-.01),(.93,.05),(.94,.065),(.80,.012),(.62,.004),(.47,.03)],FELT)
    for q in h.data.vertices:
        x,y,z=q.co;R=math.hypot(x,y)
        if R>.5:q.co.z+=.16*((x/.94)**2)*(R/.94)-.07*((y/.94)**2)+.02*math.sin(5*math.atan2(y,x))
        if z>.3:q.co.x*=.82;q.co.z-=.07*(abs(x)<.12)
    b=lathe([(.462,.03),(.468,.035),(.452,.13),(.444,.13)],BAND,h);return h
def pan():
    p=lathe([(0,0),(.42,0),(.72,.22),(.76,.23),(.76,.245),(.71,.24),(.41,.02),(0,.02)],METAL)
    for i in range(26):
        r=.36*math.sqrt(random.random());a=random.random()*6.28;sz=random.uniform(.025,.075)
        o=prim('primitive_ico_sphere_add',GOLD,p,True,subdivisions=3,radius=sz,location=(r*math.cos(a),r*math.sin(a),.03+sz*.5))
        k=[random.uniform(1,40) for _ in range(3)]
        for q in o.data.vertices: q.co*=1+.22*math.sin(q.co.x*3/sz+k[0])*math.sin(q.co.y*2.5/sz+k[1])+.12*math.sin(q.co.z*4/sz+k[2])
        o.scale=(1.2,.9,.75)
    return p
def pick():
    e=bpy.data.objects.new('pick',None);col.objects.link(e)
    prim('primitive_cylinder_add',mat('ash',.3,.6,noise=.06,scale=3,stretch=(8,8,.6)),e,True,vertices=20,radius=.055,depth=3.0,location=(0,0,0))
    cu=bpy.data.curves.new('c','CURVE');cu.dimensions='3D';sp=cu.splines.new('BEZIER');sp.bezier_points.add(2)
    for b,(x,z,r) in zip(sp.bezier_points,((-1.0,1.14,.12),(0,1.42,1),(1.0,1.14,.12))):b.co=(x,0,z);b.radius=r;b.handle_left_type=b.handle_right_type='AUTO'
    cu.bevel_depth=.08;cu.bevel_resolution=3;o=bpy.data.objects.new('c',cu);col.objects.link(o);cu.materials.append(METAL);o.parent=e;return e
def light(kind,loc,to,en,size=2):
    l=bpy.data.objects.new('L',bpy.data.lights.new('L',kind));l.data.energy=en;l.location=loc;l.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if kind=='AREA':l.data.size=size
    else:l.data.angle=math.radians(12)
    col.objects.link(l)
def cam(loc,to,lens=60):
    c=bpy.data.objects.new('C',bpy.data.cameras.new('C'));c.location=loc;c.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;col.objects.link(c);s.camera=c
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
def crate(top,wx=2.6,dy=1.5):
    for i in range(4): prim('primitive_cube_add',WOOD,None,False,size=1,location=(random.uniform(-.03,.03),-dy/2+dy*(i+.5)/4,top-.05),scale=(wx,dy/4-.02,.1))
    for i in range(3): prim('primitive_cube_add',WOOD,None,False,size=1,location=(random.uniform(-.02,.02),-dy/2+.08,top-.33-.42*i),scale=(wx-.1,.08,.39))
if which.startswith('s'):
    s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=420;bg.inputs[0].default_value=(.8,.8,.8,1);bg.inputs[1].default_value=.7
    if which=='s1': m=mark1('-abc-')
    elif which=='s3': m=lathe([(.62*math.sin(math.pi*i/60)*(1+.13*math.cos(math.pi*i/60)),.85-.85*math.cos(math.pi*i/60)) for i in range(61)],mat('egg',.7,.28))
    else: m=mark2()
    m.rotation_euler=(0,0,math.radians(-22 if which=='s1' else 24))
    if which=='s2h': h=hat();h.location=(0,.05,1.33);h.scale=(.8,.8,.84);h.rotation_euler=(0,math.radians(-7),math.radians(24))
    light('SUN',(-4,-5,7),(0,0,0),2.2);cam((0,-9,2.2),(0,0,.85),110)
elif which in('one','two'):
    bg.inputs[0].default_value=(.10,.10,.10,1)
    s.render.resolution_x=960;s.render.resolution_y=840;s.render.resolution_percentage=100
    # a studio: a curtain and a crate
    me=bpy.data.meshes.new('k');n=240;v=[];f=[]
    for i in range(n+1):
        x=-6+12*i/n;y=2.6+.16*math.sin(x*4.2+.6*math.sin(x*1.3))+.05*math.sin(x*11)
        v+=[(x,y,-2),(x,y+.05*math.sin(x*3),5)]
    f=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)];me.from_pydata(v,[],f);put(bpy.data.objects.new('k',me),CLOTH)
    crate(0,6.5,2.1)
    light('AREA',(-3.2,-3.6,3.6),(0,0,.4),260,2.2);light('AREA',(4,-3,1.5),(0,0,.5),35,3);light('AREA',(-1.5,.6,3.8),(0,2.6,1),60,1.5)
    if which=='one':
        m=mark1('GOLD!');m.rotation_euler=(0,0,math.radians(-13));m.location=(-.38,.05,0);p=pan();p.location=(1.14,-.42,.02);p.rotation_euler=(math.radians(6),0,0)
        k=pick();k.location=(.62,1.25,.55);k.rotation_euler=(math.radians(-14),math.radians(14),math.radians(-12))
        cam((.40,-7.0,1.85),(.16,0,.72),60)
    else:
        m=mark2();m.rotation_euler=(0,0,math.radians(18));m.location=(-.3,.1,0);h=hat();h.location=(-.34,.10,1.33);h.rotation_euler=(math.radians(3),math.radians(-7),math.radians(18));h.scale=(.80,.80,.84)
        p=pan();p.location=(1.12,-.45,.02);cam((.35,-7.2,1.9),(.18,0,.86),68)
else:
    s.render.film_transparent=True;s.render.resolution_x=1000;s.render.resolution_y=728;bg.inputs[0].default_value=(.85,.85,.85,1);bg.inputs[1].default_value=.75
    g=prim('primitive_plane_add',mat('g',.3,.9),None,False,size=60);g.is_shadow_catcher=True
    crate(.62,2.5,1.3)
    m=mark1('HOWDY');m.location=(-.55,-.08,.62);m.rotation_euler=(0,0,math.radians(-6));m.scale=(.8,)*3
    m=mark2();m.location=(.62,.05,.62);m.rotation_euler=(0,0,math.radians(-14));m.scale=(.8,)*3
    h=hat();h.location=(.62,.05,.62+1.06);h.scale=(.65,)*3;h.rotation_euler=(0,math.radians(6),0)
    light('SUN',(3,-5,8),(0,0,0),1.6);cam((-.55,-8.2,2.5),(-.55,0,2.25),50)
s.render.filepath=f'/home/claude/cad/out/{which}.png';bpy.ops.render.render(write_still=True)
