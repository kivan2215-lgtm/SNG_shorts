"""Run with blender -b -t 1 -P diorama_model.py. Creates the lit geometry plates."""
import bpy, math, random, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
root=Path(__file__).resolve().parent
random.seed(1980)
b=bpy
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False
s.render.threads_mode='FIXED';s.render.threads=1;s.cycles.max_bounces=2
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.world=b.data.worlds.new('Indigo studio');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.24,.31,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
s.view_settings.view_transform='AgX'
def mat(name,color,rough=.58,metal=0):
 m=b.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;return m
basalt=mat('Shale',(.125,.145,.158));sand=mat('Ochre',(.53,.315,.157));clay=mat('Ferric silt',(.38,.143,.08));salt=mat('Rock salt',(.76,.72,.59));vein=mat('Mineral vein',(.49,.52,.5));soil=mat('Marsh soil',(.21,.225,.105));grass=mat('Marsh',(.20,.33,.16));pine=mat('Bald cypress',(.05,.16,.10));pine2=mat('Cypress highlight',(.12,.26,.14));trunk=mat('Wood',(.19,.114,.07));steel=mat('Aged cream',(.78,.68,.46),.43,.17);rust=mat('Signal red',(.59,.16,.075),.38,.28);blue=mat('Navy hull',(.065,.12,.15),.37,.23);dark=mat('Shadow',(.033,.050,.055));silver=mat('Aluminium',(.48,.55,.57),.36,.5);light=mat('Warm enamel',(.95,.8,.44));ground=mat('Dark teal display',(.038,.077,.092))
collection='base'
def group(o):o['group']=collection;return o
def cube(n,p,dim,m,bev=0):
 b.ops.mesh.primitive_cube_add(size=1,location=p);o=b.context.object;o.name=n;o.dimensions=dim;b.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bev:
  mod=o.modifiers.new('Edge catchlight','BEVEL');mod.width=bev;mod.segments=2
 return group(o)
def cyl(n,a,c,r,m,r2=None,v=8):
 a=Vector(a);c=Vector(c);d=c-a;b.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(a+c)/2);o=b.context.object;o.name=n;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return group(o)
def mesh(n,verts,faces,m):
 me=b.data.meshes.new(n);me.from_pydata(verts,[],faces);me.materials.append(m);o=b.data.objects.new(n,me);s.collection.objects.link(o);return group(o)
def polygon(n,pts,top,bottom,m):
 N=len(pts);vs=[(x,y,z) for z in (bottom,top) for x,y in pts]
 return mesh(n,vs,[tuple(range(N,2*N)),tuple(reversed(range(N)))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)],m)
def trees(x,y,z,count):
 for i in range(count):
  xx=x+random.uniform(-.24,.24);yy=y+random.uniform(-.16,.16);h=random.uniform(.26,.61)
  cyl('Cypress trunk',(xx,yy,z),(xx,yy,z+h*.51),.025,trunk)
  cyl('Cypress boughs',(xx,yy,z+h*.33),(xx,yy,z+h),h*.21,random.choice((pine,pine2)),0,8)
  if i%2==0:
   cyl('Side bough',(xx-.07,yy,z+h*.26),(xx-.035,yy,z+h*.68),h*.16,pine,0,6)
def aim(o,point):o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(n,pos,power,size,col):
 d=b.data.lights.new(n,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col;o=b.data.objects.new(n,d);s.collection.objects.link(o);o.location=pos;aim(o,(0,0,-.5))
lamp('Cream softbox',(-5,-7,10),1450,7,(1,.84,.62));lamp('Cool window',(6,-3,5),850,6,(.59,.83,1));lamp('Gold rim',(0,6,8),1600,5,(1,.75,.5))
b.ops.object.camera_add(location=(4.5,-17,8.4));cam=b.context.object;s.camera=cam;cam.data.type='ORTHO'
def frame(target,scale):
 aim(cam,target);cam.data.ortho_scale=scale;b.context.view_layer.update()
def proj(v):
 u=world_to_camera_view(s,cam,Vector(v));return [u.x*720,(1-u.y)*1280]
def camera_values():
 origin=proj((0,0,0));return [origin]+[[a-b for a,b in zip(proj(c),origin)]for c in ((1,0,0),(0,1,0),(0,0,1))]
def render(name,groups,transparent=False):
 for o in s.objects:
  if 'group' in o:o.hide_render=o['group'] not in groups
 s.render.film_transparent=transparent;s.render.filepath=str(root/(name+'.png'));b.ops.render.render(write_still=True)
def groundplane():
 cube('studio floor',(0,0,-2.83),(200,200,.14),ground)
groundplane()
# The exposed front runs along y=-1.8. White chamber walls remain readable behind the water.
cube('base of specimen',(0,0,-2.57),(8,4,.38),basalt,.04)
cube('lower salt',(0,0,-2.29),(8,4,.18),salt,.02)
cube('salt rear wall',(0,.55,-1.57),(8,2.9,1.27),vein,.025)
for x in (-3.92,-2.70,-1.33,.1,1.55,2.92,3.91):
 cube('salt pillar',(x,-1.43,-1.65),(.24,1.08,1.17),salt,.055)
cube('gallery floor',(0,-1.35,-2.18),(8,1.31,.16),salt,.024)
cube('gallery roof',(0,0,-.995),(8,4,.31),salt,.028)
for z,th,m in [(-.78,.14,vein),(-.645,.13,sand),(-.49,.18,clay),(-.345,.11,sand),(-.23,.12,soil)]:
 cube('geological stratum',(0,0,z),(8,4,th),m,.015)
cube('lake bed',(0,0,-.132),(8,4,.08),sand,.015)
for j in range(34):
 x=random.uniform(-3.8,3.8);z=random.choice([-.94,-1.01,-2.2,-.63,-.51])
 cyl('thin lithologic seam',(x,-2.002,z),(min(3.98,x+random.uniform(.08,.58)),-2.005,z+random.uniform(-.015,.015)),.006,vein,v=5)
bank=[(-4,1.02),(-3.4,1.21),(-2.65,1.36),(-1.8,1.20),(-.9,1.38),(0,1.33),(1.15,1.45),(2.4,1.22),(3.35,1.39),(4,1.1),(4,2),(-4,2)]
polygon('marsh bank',bank,.24,-.11,grass)
for x in (-3.4,-2.7,-2.05,-.95,.8,1.6,2.1,3.13):trees(x,1.72,.24,3)
# A ground rail and working lights retain the scale of the mine galleries.
for gy in (-1.82,-1.55):
 cyl('gallery rail',(-3.74,gy,-2.084),(3.74,gy,-2.084),.013,basalt)
for xx in (-3.28,-2.05,-.59,.84,2.18,3.40):
 cube('gallery back shadows',(xx,-.91,-1.67),(.69,.12,.58),basalt,.035)
 cube('lamp mount',(xx-.25,-1.78,-1.17),(.19,.07,.055),dark,.007)
 cyl('lamp strip',(xx-.32,-1.82,-1.2),(xx-.18,-1.82,-1.2),.017,light)
collection='rig'
# A small period floating work platform and open steel derrick above the shallow lake.
cx,cy=-.82,-.72
cube('work barge hull',(cx,cy,.20),(1.56,.83,.20),blue,.05)
cube('work barge deck',(cx,cy,.325),(1.59,.86,.07),steel,.024)
cube('shed',(cx-.48,cy+.07,.51),(.38,.47,.31),steel,.015)
cube('shed roof',(cx-.48,cy+.08,.682),(.43,.51,.055),rust,.012)
for j in range(3):cube('shed window',(cx-.60+.105*j,cy-.17,.55),(.065,.015,.095),blue)
def corners(h):
 a=.26+(.065-.26)*h/1.66;return [(cx+.23+sx*a,cy+sy*a,.36+h) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))]
for j in range(4):
 cyl('derrick leg',corners(0)[j],corners(1.66)[j],.036,rust,.019)
for k in range(4):
 h=.415*k
 for j in range(4):
  cyl('cross lattice',corners(h)[j],corners(h+.415)[(j+1)%4],.017,steel)
  cyl('derrick belt',corners(h+.415)[j],corners(h+.415)[(j+1)%4],.017,rust)
for aa in (-.68,.64):
 for bb in (-.32,.32):cyl('deck bollard',(cx+aa,cy+bb,.35),(cx+aa,cy+bb,.42),.033,blue)
for i in range(3):
 cube('tool locker',(cx-.3+i*.18,cy+.27,.40),(.13,.13,.1),rust,.012)
cube('crown block',(cx+.23,cy,2.08),(.22,.19,.095),blue,.015)
collection='cargo'
# Render isolated cargo pontoon and move its RGBA layer along the surface in the composite.
x,y=2.1,-.03
cube('cargo hull',(x,y,.21),(1.32,.53,.18),blue,.07)
cube('cargo deck',(x,y,.305),(1.25,.49,.05),rust,.02)
for i in (-1,0,1):cube('deck hatch',(x+i*.31,y,.352),(.25,.34,.055),steel,.015)
cube('pilot house',(x-.53,y,.46),(.19,.37,.27),steel,.015)
cube('wheelhouse glass',(x-.53,y-.193,.49),(.14,.01,.07),dark)
for xx in (-.34,-.18,.0,.18,.34):
 for yy in (-.21,.21):
  cyl('rail post',(x+xx,y+yy,.32),(x+xx,y+yy,.46),.01,steel)
for yy in (-.21,.21):
 cyl('guard rail',(x-.35,y+yy,.46),(x+.4,y+yy,.46),.01,steel)
frame((0,0,-.31),16.7)
metadata={'cut':camera_values()}
render('cut_base',{'base'});render('cut_rig',{'rig'},True);render('cut_boat',{'cargo'},True)
# Small relief model of the connecting canal. The flow itself is animated in the compositor.
collection='canal'
cube('canal floor',(0,0,-2.83),(200,200,.14),ground)
cube('coastal specimen',(0,0,-.72),(7.35,5.55,3.08),sand,.10)
cube('water surface',(0,0,.86),(7.33,5.53,.10),mat('tidal water',(.035,.305,.385),.29,.10),.06)
upper=[(-3.66,2.76),(3.66,2.76),(3.66,.66),(3.0,.89),(2.65,1.27),(2.36,1.45),(2.15,1.38),(1.98,.90),(1.64,.54),(1.2,.36),(.6,.36),(0,.27),(-.6,.34),(-1,.54),(-1.37,1.04),(-1.72,1.48),(-2.3,1.63),(-2.79,1.51),(-3.37,1.07),(-3.66,.69)]
lower=[(-3.66,-2.76),(3.66,-2.76),(3.66,-.93),(3.18,-1.28),(2.70,-1.57),(2.02,-1.50),(1.68,-1.11),(1.39,-.71),(1.08,-.49),(.50,-.40),(-.1,-.37),(-.75,-.42),(-1.22,-.55),(-1.52,-.87),(-1.84,-1.28),(-2.43,-1.47),(-3.02,-1.37),(-3.66,-.88)]
for n,pts in [('upper',upper),('lower',lower)]:
 polygon(n+' floodplain',pts,1.10,.91,grass)
for x,y in [(-2.45,1.94),(-2.1,2.28),(-.9,1.52),(1.2,1.22),(2.45,2.1),(-2.36,-2.12),(-.8,-1.7),(.5,-1.32),(2.63,-2.12)]:trees(x,y,1.10,3)
for x in (-.35,.3): cube('marsh cottage',(x,1.67,1.24),(.39,.28,.28),steel,.015)
for x in (-.35,.3):
 mesh('barn roof',[(x-.24,1.46,1.38),(x-.24,1.68,1.60),(x-.24,1.88,1.38),(x+.24,1.46,1.38),(x+.24,1.68,1.60),(x+.24,1.88,1.38)],[(0,3,4,1),(1,4,5,2),(0,1,2),(3,5,4)],rust)
cam.location=(2,-10,14.5);frame((0,0,.50),15.65);metadata['canal']=camera_values()
render('canal_base',{'canal'})
(root/'diorama_camera.json').write_text(json.dumps(metadata))
