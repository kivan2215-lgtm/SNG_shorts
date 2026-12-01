"""Build a tournament tabletop and articulated outfielders in the same lighting/camera."""
import bpy, math, json, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
R=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=22
sc.cycles.use_denoising=False
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.world=bpy.data.worlds.new('West Indies daylight');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.64,.83,.89,1)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.62
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'
M={}
def color(hex):
 c=[int(hex[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(key,hex,rough=.54,metal=0):
 m=bpy.data.materials.new(key);m.diffuse_color=color(hex);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(hex);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 M[key]=m;return key
for k,h,r,m in [('oak','72492F',.36,0),('edge','203744',.58,.27),('brass','FABE63',.3,.55),('rub','985F45',.8,0),('walk','C3B992',.8,0),('green','358951',.93,0),('green2','458F50',.92,0),('white','F7EDD7',.6,0),('net','D7E6BF',.65,.08),('stand','6B7E7C',.65,.14),('standtop','F1BB6A',.65,0),('blue','526A8E',.8,0),('dark','203839',.76,0),('gold','F4BB43',.54,0),('navy','243C72',.61,0),('emerald','007353',.65,0),('red','BE4A35',.7,0),('skin','94583D',.57,0),('skin2','72432F',.57,0),('hair','291E1C',.8,0),('shoe','202425',.52,0),('sock','E2C86B',.66,0),('emeraldsock','E6D9A9',.7,0)]:
 mat(k,h,r,m)
def apply(o,m):o.data.materials.append(M[m]);return o
def cube(name,pos,size,m,bev=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.dimensions=size
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);apply(o,m)
 if bev:
  b=o.modifiers.new('machined round corner','BEVEL');b.width=bev;b.segments=3
  n=o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return o
def curves(name,lines,rad,m):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=rad;c.bevel_resolution=2;c.resolution_u=2
 for pts in lines:
  s=c.splines.new('POLY');s.points.add(len(pts)-1)
  for p,xyz in zip(s.points,pts):p.co=(*xyz,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);apply(o,m);return o
def line2(points,z=.148):
 return [(x,y,z) for x,y in points]
def rect(x0,y0,x1,y1,z=.148):
 return line2([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],z)
def lamp(name,loc,power,size,tc):
 b=bpy.data.lights.new(name,'AREA');b.energy=power;b.shape='DISK';b.size=size;b.color=tc
 o=bpy.data.objects.new(name,b);bpy.context.collection.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler()
lamp('Low afternoon sun',(-9,-7,15),2600,8,(1,.91,.71));lamp('Bounce from sky',(8,4,13),1950,11,(.73,.87,1))
camdat=bpy.data.cameras.new('orthographic broadcast');cam=bpy.data.objects.new('broadcast',camdat);bpy.context.collection.objects.link(cam);sc.camera=cam
cam.location=(2.7,-30,31);cam.rotation_euler=(-cam.location).to_track_quat('-Z','Y').to_euler();camdat.type='ORTHO';camdat.ortho_scale=26.2
def project(v):
 u=world_to_camera_view(sc,cam,Vector(v))
 return [float(u.x),float(1-u.y)]
cube('table edge',(0,0,-.41),(23.55,15.1,.7),'oak',.28)
cube('brass outline',(0,0,-.21),(23.6,15.14,.1),'brass',.13)
cube('stadium base',(0,0,-.07),(23.6,15.1,.32),'edge',.17)
cube('track',(0,0,.025),(22.9,14.5,.13),'rub',.12)
cube('field surface',(0,0,.109),(20,12.1,.059),'green',.03)
for j in range(10):
 if j%2:
  cube('mowing band',(j*2-9,0,.139),(2,12.05,.008),'green2')
L=[rect(-9.77,-5.81,9.77,5.81),line2([(0,-5.81),(0,5.81)])]
L.append(line2([(1.68*math.cos(i*2*math.pi/100),1.68*math.sin(i*2*math.pi/100)) for i in range(101)]))
for side in [-1,1]:
 x=9.77*side
 for dep,w in [(3,3.26),(1.02,1.62)]:
  L.append(line2([(x,-w),(x-side*dep,-w),(x-side*dep,w),(x,w)]))
 L.append(line2([(x-side*2.11+.043*math.cos(i*math.pi/12),.043*math.sin(i*math.pi/12)) for i in range(25)]))
 for cy in [-5.81,5.81]:
  post=curves('corner pole',[[(x,cy,.15),(x,cy,.64)]],.018,'white')
  cube('corner pennant',(x+.07,cy,.58),(.16,.023,.11),'gold')
curves('football markings',L,.026,'white')
for side in [-1,1]:
 x=side*9.77;bx=x+side*.75;top=1.17;z=.154;w=1.13
 frame=[[(x,-w,z),(x,-w,top),(x,w,top),(x,w,z)],[(bx,-w,z),(bx,-w,.83),(bx,w,.83),(bx,w,z)]]
 for y in [-w,w]:frame.extend([[(x,y,top),(bx,y,.83)],[(x,y,z),(bx,y,z)]])
 curves('aluminium posts',frame,.051,'white')
 mesh=[]
 for i in range(12):
  y=-w+i*(2*w)/11;mesh.append([(x,y,top),(bx,y,.83),(bx,y,z)])
 for j in range(5):
  zz=z+j*(.83-z)/4;mesh.append([(bx,-w,zz),(bx,w,zz)])
  u=j/4;mesh.append([(x+u*(bx-x),-w,top+u*(.83-top)),(x+u*(bx-x),w,top+u*(.83-top))])
 curves('goal net',mesh,.014,'net')
# Small stepped roofless bleachers; spectators and shadows give a stable sense of scale.
rng=random.Random(90)
for side in [-1,1]:
 for section in [-7.15,0,7.15]:
  for j in range(3):
   yy=side*(6.52+.30*j);zz=.19+.13*j
   cube('stepped bench',(section,yy,zz),(5.85,.3,.17),'stand',.045)
   pts=[]
   for k in range(16):
    if rng.random()<.18:continue
    xx=section-2.7+k*.36+rng.uniform(-.035,.035)
    pts.append((xx,yy,zz+.12))
   # Each row is instanced as a low-poly row of spectator silhouettes.
   for zzoff,rad,ma in [(.015,.058,rng.choice(['gold','blue','red','white'])),(.10,.043,'skin2')]:
    curves('crowd silhouettes',[[(a,b,c+zzoff),(a,b,c+zzoff+.064)] for a,b,c in pts],rad,ma)
sc.render.resolution_x=1050;sc.render.resolution_y=640;sc.render.resolution_percentage=100
bpy.context.view_layer.update()
refs={'origin':project((-9.77,-5.81,.16)),'right':project((9.77,-5.81,.16)),'far':project((-9.77,5.81,.16)),'up':project((-9.77,-5.81,1.16))}
(R/'projection.json').write_text(json.dumps(refs));sc.render.filepath=str(R/'table.png');bpy.ops.render.render(write_still=True)
# Isolate the same camera and materials; one atlas, two kits, four strides plus keeper.
for o in list(sc.objects):
 if o.type not in ['CAMERA','LIGHT']:bpy.data.objects.remove(o,do_unlink=True)
def sphere(name,pos,scale,m,rot=0):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=pos);o=bpy.context.object;o.name=name;o.scale=scale;o.rotation_euler.z=rot;apply(o,m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def limb(a,b,r,m):
 v=Vector(b)-Vector(a);o=sphere('jointed limb',(Vector(a)+Vector(b))*.5,(r,r,v.length*.52+.017),m);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
def player(base,phase,team):
 origin=Vector(base);angle=(-.52 if team==0 else .52)
 def pt(x,y,z):return tuple(origin+Vector((x*math.cos(angle)-y*math.sin(angle),x*math.sin(angle)+y*math.cos(angle),z)))
 kit='gold' if team==0 else 'emerald';shorts='navy' if team==0 else 'red';sock='sock' if team==0 else 'emeraldsock';skin='skin' if team==0 else 'skin2'
 sphere('shorts',pt(0,0,.78),(.20,.14,.17),shorts,angle)
 sphere('jersey',pt(0,0,1.11),(.234,.155,.31),kit,angle)
 sphere('collar',pt(0,0,1.37),(.105,.097,.053),shorts,angle)
 sphere('neck',pt(0,0,1.42),(.076,.075,.09),skin)
 sphere('face',pt(0,0,1.57),(.128,.128,.163),skin)
 sphere('hair',pt(0,.015,1.67),(.127,.126,.086),'hair');sphere('nose',pt(0,-.117,1.56),(.033,.043,.04),skin)
 for j in [-1,1]:
  sw=math.sin(phase)*j
  shoulder=pt(.194*j,0,1.29);elbow=pt(.28*j,.09*sw,1.07);hand=pt(.32*j,-.10+.12*sw,.93+.10*abs(sw))
  limb(shoulder,elbow,.078,kit);limb(elbow,hand,.058,skin);sphere('hand',hand,(.055,.054,.065),skin)
  hip=pt(.11*j,0,.78);knee=pt(.116*j,-.14*sw,.46+.06*abs(sw));ankle=pt(.13*j,-.26*sw,.105+.10*max(sw,0))
  limb(hip,knee,.098,shorts);mid=tuple((Vector(knee)+Vector(ankle))*.5)
  limb(knee,mid,.072,skin);limb(mid,ankle,.072,sock)
  foot=Vector(ankle)+Vector((0,-.06,-.035));sphere('leather boot',foot,(.087,.151,.065),'shoe',angle)
sc.render.resolution_x=800;sc.render.resolution_y=400;camdat.ortho_scale=8
bpy.context.view_layer.update()
right=cam.matrix_world.to_quaternion()@Vector((1,0,0));up=cam.matrix_world.to_quaternion()@Vector((0,1,0))
for team in range(2):
 for j in range(4):
  base=right*(-3+2*j)+up*(.25-2*team)
  player(tuple(base),j*math.pi/2+math.pi/4,team)
sc.render.filepath=str(R/'players.png');bpy.ops.render.render(write_still=True)
