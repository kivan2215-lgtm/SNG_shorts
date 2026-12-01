"""Two desk-scale practical effects photographed with the same virtual lens and light."""
import sys, math, random, json
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
kind=sys.argv[-1]
assert kind in ('clip','land')
out=root/(kind+'_frames');out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False
sc.render.threads_mode='FIXED';sc.render.threads=2
sc.world=bpy.data.worlds.new('Window light');sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.82,.88,1,1)
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48
sc.view_settings.view_transform='AgX';sc.render.resolution_x=668;sc.render.resolution_y=600;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.fps=30
mats={}
def color(h):
 c=[int(h[j:j+2],16)/255 for j in (0,2,4)];return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)
def mat(name,h,rough=.5,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=color(h);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(h);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;mats[name]=m
for m in [('wood','865333',.56,0),('grain','75472E',.6,0),('teal','245953',.68,0),('teal2','4A7970',.68,0),('paper','F4E3B5',.85,0),('page','D5BF8E',.8,0),('shadowpage','A9926A',.75,0),('indigo','29455B',.67,0),('ink','424A46',.65,0),('brass','D8AF62',.24,.67),('steel','A7B7BB',.19,.88),('red','C34E39',.57,0),('darkred','763B34',.56,0),('rubber','2C373A',.62,0),('stem','62553C',.71,0),('grass','709958',.83,0),('leaf','426B49',.84,0),('leaf2','7B9252',.80,0),('soil','976946',.81,0),('ochre','CF9D5D',.74,0),('cream','F2CE91',.95,0),('clay','BA6541',.91,0)]:mat(*m)
def use(o,m):o.data.materials.append(mats[m]);return o
def cube(name,p,dims,m,bevel=0,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=name;o.dimensions=dims
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);use(o,m)
 if bevel:
  v=o.modifiers.new('Smooth edges','BEVEL');v.width=bevel;v.segments=3
  o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 if parent:o.parent=parent
 return o
def poly(name,paths,r,m,be=3):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=1;c.bevel_depth=r;c.bevel_resolution=be;c.use_fill_caps=True
 for pts in paths:
  s=c.splines.new('POLY');s.points.add(len(pts)-1)
  for i,point in enumerate(pts):s.points[i].co=(*point,1)
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);return use(o,m)
def sphere(name,p,scale,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=p);o=bpy.context.object;o.name=name;o.scale=scale;use(o,m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def cyl(name,p,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=36,radius=r,depth=d,location=p);o=bpy.context.object;o.name=name
 for f in o.data.polygons:f.use_smooth=f.normal.z<.9 and f.normal.z>-.9
 return use(o,m)
def mesh(name,verts,faces,m):
 d=bpy.data.meshes.new(name);d.from_pydata(verts,[],faces);d.update();o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);return use(o,m)
def light(name,p,energy,size,tc):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=tc
 o=bpy.data.objects.new(name,d);bpy.context.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector((0,0,.45))-o.location).to_track_quat('-Z','Y').to_euler()
light('Soft light through window',(-4,-4,9),1250,6,(1,.91,.72));light('Cool skylight',(5,2,7),900,6,(.73,.91,1))
camd=bpy.data.cameras.new('Photographic view');cam=bpy.data.objects.new('Photographic view',camd);bpy.context.collection.objects.link(cam);sc.camera=cam;camd.type='ORTHO'
def camera(p,target,scale):cam.location=p;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.ortho_scale=scale
def empty(name):
 o=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(o);return o
def motion(o,prop,marks):
 for f,v in marks:
  setattr(o,prop,v);o.keyframe_insert(data_path=prop,frame=f)
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='BEZIER';k.handle_left_type=k.handle_right_type='AUTO_CLAMPED'
cube('Teak desktop',(0,.3,-.25),(30,25,.46),'wood',.13)
rng=random.Random(43)
for j in range(16):
 y=-7+j*.90
 poly('Subtle wood grain',[[(-14,y,-.018),(-5,y+.09,-.017),(5,y-.05,-.017),(14,y+.11,-.016)]],.007,'grain',1)
def paperstack(x,y,w,h,n=5):
 cube('Cloth cover',(x,y,.070),(w+.16,h+.15,.14),'teal',.095)
 for j in range(n):
  cube('Sheet edge',(x+.018*math.sin(j),y+.014*math.cos(j),.163+j*.052),(w,h,.05),('paper','page','paper','shadowpage')[j%4],.027)
 cube('Writing sheet',(x,y,.170+n*.052),(w,h,.055),'paper',.025)
 return .20+n*.052
if kind=='clip':
 camera((3.3,-11,10.7),(0,0,.45),7.8)
 z=paperstack(0,0,4.45,5.6,6)
 # Brass index tabs and printed form rules; these are editorial props.
 for j in range(3):cube('Index tab',(2.27,.97-j*.67,z-.04),(.35,.42,.04),('ochre','darkred','teal2')[j],.035)
 poly('Form entries',[[(-1.77,-1.96+j*.22,z+.012),(1.35-j%3*.26,-1.96+j*.22,z+.012)] for j in range(5)],.013,'shadowpage')
 # A cut-out human attachment, wearing a navy vest on the ivory stock.
 panel=cube('Portrait mount',(-.12,.56,z+.048),(2.39,2.65,.07),'cream',.07)
 cube('Portrait ground',(-.12,.56,z+.09),(2.17,2.42,.04),'teal2',.05)
 silhouette=[(-.76,-.32,z+.124),(-.68,.06,z+.124),(-.36,.26,z+.124),(-.22,.3,z+.124),(-.22,.49,z+.124),(.1,.49,z+.124),(.1,.3,z+.124),(.38,.17,z+.124),(.58,-.05,z+.124),(.65,-.32,z+.124)]
 mesh('Silhouette shoulders',silhouette,[tuple(range(len(silhouette)))],'indigo')
 sphere('Silhouette head',(-.06,.70,z+.136),(.33,.42,.050),'paper')
 # Single continuous, open Gem wire with two U-bends and a lower turn.
 def arc(cx,cy,r,a,b):
  return [(cx+r*math.cos(math.radians(q)),cy+r*math.sin(math.radians(q))) for q in [a+(b-a)*i/24 for i in range(25)]]
 outline=[(.58,-1.52),(.58,.92)]+arc(0,.92,.58,0,180)[1:]+[(-.58,-.91)]+arc(-.075,-.91,.505,180,360)[1:]+[(.43,.76)]+arc(-.02,.76,.45,0,180)[1:]+[(-.47,-.55)]
 clip=poly('Large bent spring-steel paper clip',[[(x,y,.71+.035*j/len(outline)) for j,(x,y) in enumerate(outline)]],.075,'steel',5)
 motion(clip,'location',[(1,(.72,2.28,.75)),(12,(.41,1.97,.67)),(31,(.04,.92,.06)),(37,(0,.87,-.01)),(43,(0,.87,0))])
 motion(clip,'rotation_euler',[(1,(.10,-.1,-.16)),(31,(0,0,-.06)),(43,(0,0,-.04))])
else:
 camera((3.2,-12,10.6),(0,.15,.72),11.1)
 z=paperstack(-.04,0,8.35,5.33,5)
 cube('Book gutter',(-.36,.02,z+.012),(.065,5.30,.048),'shadowpage',.02)
 lx=-2.45
 for j in range(12):
  yy=-2.13+j*.34
  poly('Ledger ruling',[[(-3.81,yy,z+.035),(-.68,yy,z+.035)]],.009,'shadowpage',1)
 for x in [-3.46,-1.52]:poly('Book columns',[[(x,-2.08,z+.036),(x,2.11,z+.036)]],.008,'shadowpage',1)
 # A small cadastral diorama rises physically from the right page.
 cube('Earthen plot',(1.91,.04,z+.145),(3.61,3.84,.25),'soil',.13)
 cube('Crop bed',(1.92,.04,z+.30),(3.39,3.63,.12),'grass',.07)
 top=z+.38
 for j in range(10):
  yy=-1.55+j*.28
  poly('Planting rows',[[(.43,yy,top),(1.39,yy+.04,top+.026),(2.56,yy+.02,top),(3.48,yy+.035,top)]],.039,'leaf2',2)
 # Render scale house and trees, with wall thickness, sloping clay roof and lintel.
 cube('Little house',(2.70,.95,top+.33),(.95,.77,.66),'cream',.033)
 for s in [-1,1]:
  r=cube('Earthen roof slope',(2.7,.95+s*.237,top+.76),(1.13,.60,.07),'clay',.024);r.rotation_euler.x=-s*.42
 cube('Door',(2.69,.558,top+.235),(.24,.043,.47),'darkred',.016)
 for x in [2.38,3.03]:cube('Shutter',(x,.555,top+.36),(.14,.036,.19),'teal',.01)
 for x,y,h in [(.76,.89,1.2),(1.34,1.43,.86),(3.36,-.89,.65)]:
  cyl('Tree trunk',(x,y,top+h*.28),.078,h*.58,'stem')
  for j in range(5):
   a=j*2.4
   sphere('Foliage',(x+.17*math.sin(a),y+.14*math.cos(a),top+h*(.67+.04*j)),(.27,.22,.27),('leaf','leaf2')[j%2])
 # On impact the red registry line appears; the ink remains after the stamp lifts.
 pos=(-2.30,.25)
 ink=empty('Red impression')
 stamp=empty('Hand stamp')
 foot=cube('Rubber stamp foot',(0,0,.075),(2.05,.83,.15),'rubber',.07,stamp)
 cube('Brass ferrule',(0,0,.20),(2.10,.88,.12),'brass',.065,stamp)
 cube('Rosewood block',(0,0,.39),(2.08,.86,.30),'darkred',.075,stamp)
 for obj in [cyl('Brass knob collar',(0,0,.61),.22,.20,'brass'),sphere('Turned wooden grip',(0,0,.94),(.25,.25,.39),'wood'),sphere('Knob cap',(0,0,1.20),(.37,.37,.22),'wood')]:obj.parent=stamp
 ring=poly('Red ink frame',[[(-.88,-.30,.018),(.88,-.30,.018),(.88,.30,.018),(-.88,.30,.018),(-.88,-.30,.018)]],.028,'red');ring.parent=ink
 for j in range(4):
  o=cube('Ink hatch',(-.57+.38*j,0,.02),(.22,.20,.022),'red',.013,ink)
 ink.location=(*pos,z+.034)
 motion(ink,'scale',[(1,(.0001,.0001,.0001)),(15,(.0001,.0001,.0001)),(16,(1,1,1)),(43,(1,1,1))])
 motion(stamp,'location',[(1,(pos[0]-.28,pos[1]+.18,z+1.7)),(8,(pos[0]-.15,pos[1]+.09,z+1.52)),(16,(*pos,z+.041)),(20,(*pos,z+.041)),(34,(pos[0]-.49,pos[1]+.94,z+1.63)),(43,(pos[0]-.66,pos[1]+1.04,z+1.68))])
 motion(stamp,'rotation_euler',[(1,(-.11,.11,-.07)),(16,(0,0,0)),(20,(0,0,0)),(43,(-.16,.14,-.09))])
sc.frame_start=1;sc.frame_end=43;sc.render.filepath=str(out/'f')
bpy.ops.render.render(animation=True)
