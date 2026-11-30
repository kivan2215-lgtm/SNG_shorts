"""Original chess and arbiter-table still life. Run with blender -b -t 2 -P tabletop.py."""
import bpy, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
from math import pi,sin,cos
P=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.cycles.max_bounces=5
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.world.color=(.23,.24,.27)
s.view_settings.view_transform='AgX'
s.render.threads_mode='FIXED';s.render.threads=2

def color(h):
 a=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in a)+(1.,)
def mat(name,h,rough=.43,metal=0,grain=False):
 m=bpy.data.materials.new(name);m.diffuse_color=color(h);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links;b=n.get('Principled BSDF');b.inputs['Base Color'].default_value=color(h);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if grain:
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5;tex.inputs['Detail'].default_value=3.5
  coord=n.new('ShaderNodeTexCoord');vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY';vec.inputs[1].default_value=(.38,4.5,8)
  l.new(coord.outputs['Object'],vec.inputs[0]);l.new(vec.outputs[0],tex.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');r=ramp.color_ramp;c=color(h);r.elements[0].position=.13;r.elements[0].color=tuple(v*.47 for v in c[:3])+(1,);r.elements[1].position=.88;r.elements[1].color=tuple(min(1,v*1.34)for v in c[:3])+(1,);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],b.inputs['Base Color'])
 return m
wood=mat('Walnut cabinet','855037',.40,grain=True);table=mat('Teak table','614838',.43,grain=True);boxwood=mat('Boxwood','dcc18f',.34,grain=True)
ebony=mat('Ebony chessmen','3b2821',.29,grain=True);maple=mat('Maple squares','d7bb85',.41,grain=True);brown=mat('Walnut squares','735342',.40,grain=True)
brass=mat('Aged brass','b5a16f',.27,.58);bronze=mat('Case edges','8c704b',.32,.53);ink=mat('Ink','183837',.46);cream=mat('Ivory dial','f0dfb9',.40);felt=mat('Bottle-green felt','234846',.84);dark=mat('Blackened rim','242726',.36)
purple=mat('Violet yoghurt','b678b7',.26);lighter=mat('Lighter yoghurt swirl','c495ca',.26);glass=mat('Cut glass','b9beae',.20,.40);paper=mat('Paper','dfceaa',.71);charcoal=mat('Stamp handle','5a2730',.4)
def smooth(o):
 for f in o.data.polygons:f.use_smooth=True
def mesh(name,verts,faces,m):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);s.collection.objects.link(o);o.data.materials.append(m);return o
def box(name,x,y,z,ax,ay,az,m,bev=0,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.name=name
 for v in o.data.vertices:v.co.x*=ax;v.co.y*=ay;v.co.z*=az
 o.rotation_euler.z=rot;o.data.materials.append(m)
 if bev:
  b=o.modifiers.new('Rounded corners','BEVEL');b.width=bev;b.segments=3
  o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return o
def cyl(name,x,y,z,r,depth,m,verts=48):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=depth,location=(x,y,z));o=bpy.context.object;o.name=name;o.data.materials.append(m);smooth(o);return o
def lathe(name,x,y,z,profile,m,n=40):
 pts=[];faces=[]
 for h,r in profile:
  for j in range(n):pts.append((x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z+h))
 for k in range(len(profile)-1):
  for j in range(n):faces.append((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j))
 faces+=[tuple(range(n-1,-1,-1)),tuple(range((len(profile)-1)*n,len(profile)*n))]
 o=mesh(name,pts,faces,m);smooth(o);return o
def ball(name,x,y,z,ax,ay,az,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1,location=(x,y,z));o=bpy.context.object;o.name=name;o.scale=(ax,ay,az);o.data.materials.append(m);smooth(o);return o
def tube(name,points,r,m):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=3;cu.bevel_depth=r;cu.bevel_resolution=2
 sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for p,q in zip(sp.points,points):p.co=(*q,1)
 o=bpy.data.objects.new(name,cu);s.collection.objects.link(o);cu.materials.append(m);return o
def target(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,p,t,power,hue,size):
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=hue;target(o,t)
bpy.ops.object.camera_add(location=(.9,-12,10));cam=bpy.context.object;target(cam,(0,.1,0));s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=10.65
light('Window',(-3.4,-2.8,8),(0,0,0),920,(1,.83,.65),5)
light('Daylight bounce',(3,1,7),(0,1,0),500,(.76,.83,1),5.5)
light('Brass rim',(1,5,3),(0,0,0),180,(1,.77,.48),3)
box('Table',0,0,-.16,22,24,.30,table,.07)
box('Green table covering',0,-1.35,.018,8.7,8.4,.06,felt,.1)
# A scorepad and cropped captured pieces give context without implying a historical position.
box('Scorepad cover',-1.72,4.96,.03,1.68,1.87,.09,bronze,.025,-.13)
box('Unmarked scoresheet',-1.72,4.965,.085,1.60,1.79,.025,paper,.01,-.13)
for j in range(8):
 line=box('Scoresheet rule',-1.7-(j-4)*.020,4.45+j*.15,.103,1.27,.008,.004,bronze,0,-.13)
box('Pencil',-.49,4.77,.085,.054,1.55,.056,ink,.012,-.34)
# Rotated low tournament board. Each square has the correct alternating colour.
boardy=-.28;side=.61;bz=.30
box('Board surround',0,boardy,.14,5.32,5.32,.22,wood,.055)
box('Brass line',0,boardy,.26,4.98,4.98,.035,brass,.012)
for i in range(8):
 for j in range(8):
  x=(i-3.5)*side;y=boardy+(j-3.5)*side
  box('Square',x,y,.29,side*.999,side*.999,.045,maple if (i+j)%2 else brown)
def piece(col,row,kind,m):
 x=(col-3.5)*side;y=boardy+(row-3.5)*side;z=.316
 profile=[(0,.155),(.035,.182),(.070,.184),(.087,.161),(.11,.139),(.14,.14),(.16,.117),(.235,.076),(.266,.076),(.28,.115),(.30,.118),(.32,.089)]
 sc={'p':.81,'b':1.09,'r':1.05,'k':1.16,'q':1.13,'n':1.02}[kind]
 lathe('Turned base',x,y,z,[(h*sc,r*sc)for h,r in profile],m);top=z+.32*sc
 if kind=='p':ball('Pawn',x,y,top+.082,.105,.105,.112,m)
 if kind=='b':
  lathe('Bishop mitre',x,y,top,[(0,.08),(.025,.135),(.065,.136),(.14,.08),(.19,.019)],m);ball('Bishop tip',x,y,top+.178,.036,.036,.05,m)
  tube('Mitre groove',[(x-.048,y-.11,top+.07),(x+.045,y-.09,top+.14)],.009,bronze)
 if kind in ['r','k','q']:
  lathe('Castle turret',x,y,top,[(0,.087),(.035,.091),(.11,.14),(.145,.14)],m)
  if kind=='r':
   for j in range(6):
    a=pi*j/3;box('Crenellation',x+.108*cos(a),y+.108*sin(a),top+.160,.060,.056,.055,m,.006,a)
  if kind=='k':
   box('King finial',x,y,top+.207,.055,.055,.15,m,.007);box('King finial',x,y,top+.225,.137,.054,.040,m,.005)
  if kind=='q':
   for j in range(6):
    a=pi*j/3;ball('Crown pearl',x+.104*cos(a),y+.104*sin(a),top+.168,.035,.035,.058,m)
   ball('Queen finial',x,y,top+.20,.040,.040,.07,m)
 if kind=='n':
  outline=[(-.12,0),(.13,0),(.11,.09),(.074,.17),(.014,.215),(-.07,.18),(-.13,.178),(-.17,.206),(-.16,.252),(-.086,.30),(-.046,.355),(.016,.327),(.071,.348),(.108,.27),(.122,.19),(.11,.10)]
  vv=[(x+u,y+d,top+v)for d in [-.064,.064]for u,v in outline];N=len(outline);ff=[tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j)for j in range(N)]
  o=mesh('Knight horse',vv,ff,m);b=o.modifiers.new('Carved edges','BEVEL');b.width=.020;b.segments=3;o.modifiers.new('Face normals','WEIGHTED_NORMAL')
  for dy in [-.068,.068]:ball('Eye',x-.055,y+dy,top+.259,.016,.009,.016,brass)
# Archive PGN, game 2 after Black's 24th move. The exact second the drink arrived
# relative to White's next move is not established.
board_state='r2r2k1/6pp/p4p2/1p2n3/8/1P2B2P/P4PP1/R2R2K1'
for j,rank in enumerate(reversed(board_state.split('/'))):
 col=0
 for ch in rank:
  if ch.isdigit():col+=int(ch)
  else:
   piece(col,j,ch.lower(),boxwood if ch.isupper() else ebony);col+=1
 assert col==8
def dial(name,x,y,z,r,rotation):
 # front is toward negative Y, positive dial up in world.
 from mathutils import Matrix
 pivot=bpy.data.objects.new(name,None);s.collection.objects.link(pivot);pivot.location=(x,y,z);pivot.rotation_euler.x=rotation
 def own(o):o.parent=pivot;return o
 for n,rr,dep,off,material in [('bezel',1.0,.09,0,bronze),('inner lip',.94,.035,.06,dark),('ivory face',.91,.022,.082,cream)]:
  own(cyl(n,0,0,off,r*rr,dep,material))
 for j in range(60):
  a=2*pi*j/60;long=j%5==0;rd=.76 if long else .79;length=.12 if long else .06
  own(box('Hour' if long else 'Minute',r*rd*sin(a),r*rd*cos(a),.099,.021*r if long else .011*r,r*length,.005,ink,0,-a))
 for angle,length in [(2.52,.46),(6.07,.67)]:
  a=angle;own(tube('Clock hand',[(0,0,.108),(r*length*sin(a),r*length*cos(a),.108)],.017*r,ink))
 own(ball('Hand hub',0,0,.120,.039*r,.039*r,.015,brass))
 return pivot
# Double mechanical chess clock with separate stopping plungers.
box('Clock case',.69,2.66,.61,2.03,.72,1.03,wood,.11)
for x in [.23,1.16]:
 dial('Chess clock',x,2.29,.61,.385,1.16)
 lathe('Chess clock button',x,2.63,1.10,[(0,.08),(.12,.045),(.13,.12),(.205,.12)],brass)
def cup(x,y):
 z=.05
 lathe('Pressed glass foot',x,y,z,[(0,.27),(.025,.32),(.072,.29),(.12,.24)],glass)
 # Reflective vertical facets run along the outside up to the rim.
 lathe('Ribbed clear tumbler',x,y,z,[(.08,.254),(.12,.275),(.68,.355),(.71,.364),(.725,.36)],glass,36)
 lathe('Purple fruit yoghurt',x,y,z,[(.705,.346),(.738,.349),(.751,.329),(.758,.19),(.745,.01)],purple,64)
 # The side walls have a dark berry fill seen through cut glass.
 lathe('Yoghurt visible inside the side walls',x,y,z,[(.15,.277),(.67,.354),(.69,.351)],purple,36)
 pts=[]
 for j in range(85):
  a=j/84*2.05*pi;r=.033+.224*j/84;pts.append((x+r*cos(a),y+r*sin(a),z+.755+.007*sin(2*a)))
 tube('Cream swirl',pts,.014,lighter)
 # View-facing facets reflect the colour of the contents through the clear glass.
 for j in range(20):
  a=2*pi*j/20;r1=.283;r2=.355
  tube('Glass fluting',[(x+r1*cos(a),y+r1*sin(a),z+.16),(x+r2*cos(a),y+r2*sin(a),z+.68)],.011,glass)
 # Silver spoon leans behind, clear of the contents and rim.
 tube('Spoon handle',[(x+.16,y+.15,z+.63),(x+.35,y+.30,z+1.04)],.025,brass);ball('Spoon knob',x+.35,y+.30,z+1.04,.034,.035,.057,brass)
cup(-2.06,2.57)
def proj(p):
 bpy.context.view_layer.update();v=world_to_camera_view(s,cam,Vector(p));return [round(v.x*720,2),round((1-v.y)*1280,2)]
data={'cup':proj((-2.06,2.57,.80)),'piece':proj((.32,-.15,.4))}
s.render.filepath=str(P/'signal.render.jpg');bpy.ops.render.render(write_still=True);os.replace(P/'signal.render.jpg',P/'signal.jpg')
if os.getenv('YOG_ONLY_SIGNAL')=='1':raise SystemExit(0)
# Arbiter table, camera looking almost straight down. Original illustration.
for o in list(s.objects):
 if o.type in ['MESH','CURVE','EMPTY']:bpy.data.objects.remove(o,do_unlink=True)
cam.location=(0,-6,15);target(cam,(0,0,0));cam.data.ortho_scale=10.0
box('Walnut table',0,0,-.13,18,22,.26,wood)
box('Worn green desk blotter',0,0,.026,6.38,8.66,.072,felt,.085)
box('File cover',.35,-1.35,.103,4.67,4.04,.075,bronze,.026,-.036)
for j in range(5):box('Carbon paper',.30-.007*j,-1.32+.017*j,.154+j*.007,4.46,3.91,.005,paper,.003,-.025+.004*j)
cup(-1.48,1.71)
# Mechanical clock for the service time. Overlay hands will follow projected face.
X,Y=1.03,1.68;r=1.03;z=.24
cyl('Case',X,Y,z,r,.36,bronze);cyl('Dark ring',X,Y,.437,r*.964,.055,dark);cyl('Parchment dial',X,Y,.468,r*.915,.026,cream)
for j in range(60):
 a=2*pi*j/60;long=j%5==0;rr=.852 if long else .867
 box('Dial index',X+r*rr*sin(a),Y+r*rr*cos(a),.487,.026 if long else .009,.105 if long else .049,.008,ink,0,-a)
# Period writing implement, metal nib, restrained detail.
box('Fountain pen',2.82,-1.05,.18,.123,2.40,.12,charcoal,.055,-.22)
box('Pen clip',2.94,-.43,.23,.028,.55,.027,brass,.009,-.22)
for j in [-1,1]:
 tube('Pen nib',[(2.55,-2.21,.13),(2.58+.042*j,-2.10,.16)],.012,brass)
data.update(dial=proj((X,Y,.508)),dial_x=proj((X+r,Y,.508)),dial_y=proj((X,Y+r,.508)),ruled_paper=[proj((-.99,-.1,.2)),proj((1.55,-1.35,.2))],rule_cup=proj((-1.48,1.71,.8)),paper_nw=proj((-1.83,.47,.19)),paper_se=proj((2.45,-3.15,.19)))
(P/'coordinates.json').write_text(json.dumps(data))
s.render.filepath=str(P/'rule.jpg');bpy.ops.render.render(write_still=True)
# Closed score cabinet, overhead with a subtle perspective on its hinges.
for o in list(s.objects):
 if o.type in ['MESH','CURVE','EMPTY']:bpy.data.objects.remove(o,do_unlink=True)
cam.location=(0,-4.1,15);target(cam,(0,0,0));cam.data.ortho_scale=9.9
box('Green tournament cloth',0,0,-.12,16,24,.24,felt)
box('Walnut score cabinet',0,.32,.18,5.17,4.32,.32,wood,.10)
box('Bead moulding',0,.32,.337,5.02,4.17,.065,brass,.038)
box('Enamel cabinet face',0,.32,.382,4.90,4.05,.073,ink,.038)
# The inner dark and pale leaves are separate physical matte surfaces.
for x in [-1.18,1.18]:
 box('Brass name strip',x,1.51,.44,2.10,.40,.047,cream,.018)
 box('Inset number window',x,.49,.452,1.83,1.39,.078,dark,.048)
 for side in [-1,1]:
  box('Split flap',x,.49+side*.292,.505,1.65,.569,.044,ink if x<0 else charcoal,.026)
 for dx in [-.76,.76]:
  box('Hinge',x+dx,.49,.55,.081,.11,.044,brass,.017)
for x in [-2.26,2.26]:
 for y in [-1.47,2.11]:
  cyl('Screw',x,y,.442,.049,.022,bronze,20)
  box('Screw groove',x,y,.455,.052,.008,.004,dark,0,.51+x*.12)
box('Draws linen strip',0,-.81,.448,4.44,.50,.043,paper,.011)
# Old club desk surroundings; a couple of off-board pawns.
for x,y,m in [(-2.2,3.43,ebony),(-1.61,3.81,boxwood),(2.23,-2.72,ebony)]:
 lathe('Turned spare pawn',x,y,0,[(0,.16),(.04,.19),(.09,.15),(.17,.10),(.28,.064),(.32,.10),(.35,.09)],m);ball('Pawn top',x,y,.43,.12,.12,.13,m)
for key,point in {'s_name_l':(-1.18,1.51,.472),'s_name_r':(1.18,1.51,.472),'s_num_l':(-1.18,.49,.542),'s_num_r':(1.18,.49,.542),'s_draws':(0,-.81,.478),'s_games':(0,-1.35,.43),'s_comp':(0,1.99,.43)}.items():data[key]=proj(point)
(P/'coordinates.json').write_text(json.dumps(data))
s.render.filepath=str(P/'score.jpg');bpy.ops.render.render(write_still=True)
