import bpy, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
R=Path(__file__).resolve().parent
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=26
sc.cycles.use_denoising=False
sc.render.threads_mode='FIXED'
sc.render.threads=3
sc.render.resolution_x=720;sc.render.resolution_y=1280
sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX'
sc.world.color=(.22,.18,.13)
world=sc.world
world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.29,.24,.19,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.33

def mkmat(name,col,rough=.37,grain=None,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True
 n=m.node_tree.nodes; links=m.node_tree.links;p=n.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*col,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if grain:
  tex=n.new('ShaderNodeTexCoord');mix=n.new('ShaderNodeVectorMath');mix.operation='MULTIPLY'
  links.new(tex.outputs['Object'],mix.inputs[0])
  mix.inputs[1].default_value=grain
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.4;noise.inputs['Detail'].default_value=3.5;noise.inputs['Distortion'].default_value=.65
  links.new(mix.outputs[0],noise.inputs['Vector'])
  ramp=n.new('ShaderNodeValToRGB');el=ramp.color_ramp.elements;el[0].position=.18;el[0].color=tuple(c*.64 for c in col)+(1,);el[1].position=.81;el[1].color=tuple(min(1,c*1.28) for c in col)+(1,)
  links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],p.inputs['Base Color'])
  bu=n.new('ShaderNodeBump');bu.inputs['Strength'].default_value=.12;bu.inputs['Distance'].default_value=.011
  links.new(noise.outputs['Fac'],bu.inputs['Height']);links.new(bu.outputs['Normal'],p.inputs['Normal'])
 return m
MAP=mkmat('Quarter-sawn maple',(.57,.32,.14),.33,(2,34,57))
WAL=mkmat('Smoked walnut',(.14,.052,.018),.35,(3,30,53))
LIM=mkmat('Local satin brass',(.47,.245,.076),.29,metal=.54)
FELT=mkmat('Muted emerald baize',(.017,.082,.055),.81,(37,48,48))
BOX=mkmat('Oiled British boxwood',(.56,.274,.093),.27,(26,39,2.8))
EBON=mkmat('Carved rosewood',(.05,.013,.006),.40,(17,23,2))
DARK=mkmat('Polished dark incisions',(.082,.027,.009),.50)
EYE=mkmat('Dark amber carved eyes',(.119,.046,.018),.30)
def assign(o,m):
 o.data.materials.append(m);return o
def cube(name,xyz,dim,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=xyz);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  mo=o.modifiers.new('Rounded joinery','BEVEL');mo.width=bevel;mo.segments=3
  n=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return assign(o,m)
board=[]
board+=[cube('Felt table',(0,0,-.47),(40,40,.24),FELT,.07),cube('Solid walnut surround',(0,0,-.225),(8.84,8.84,.34),WAL,.085),cube('Maple frame string',(0,0,-.063),(8.42,8.42,.04),MAP,.025),cube('Walnut inner frame',(0,0,-.042),(8.35,8.35,.04),WAL,.016),cube('Brass string',(0,0,-.02),(8.075,8.075,.035),LIM,.012)]
for x in range(8):
 for y in range(8):
  board.append(cube('Inlaid square',(-3.5+x,-3.5+y,-.007),(.999,.999,.023),MAP if (x+y)%2 else WAL,.004))
def lathe(name,profile,pos,mat,steps=72):
 verts=[];faces=[]
 for z,r in profile:
  for a in range(steps):
   th=math.tau*a/steps;verts.append((r*math.cos(th),r*math.sin(th),z))
 for k in range(len(profile)-1):
  for i in range(steps):faces.append((k*steps+i,k*steps+(i+1)%steps,(k+1)*steps+(i+1)%steps,(k+1)*steps+i))
 faces.append(tuple(reversed(range(steps))));faces.append(tuple((len(profile)-1)*steps+i for i in range(steps)))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);o.location=pos;assign(o,mat)
 for f in me.polygons:f.use_smooth=True
 return o
base=[(.015,.30),(.02,.375),(.04,.392),(.07,.398),(.09,.39),(.101,.349),(.119,.348),(.129,.382),(.151,.393),(.18,.374),(.201,.344),(.229,.316),(.269,.287),(.303,.260),(.322,.257),(.334,.296),(.351,.309),(.371,.300),(.381,.277),(.415,.267)]
pp=[(0,.23),(.03,.30),(.08,.31),(.13,.27),(.19,.22),(.27,.16),(.35,.136),(.44,.13),(.48,.18),(.52,.19),(.55,.15),(.57,.09),(.60,.12),(.65,.16),(.71,.17),(.77,.15),(.82,.10),(.84,.035)]
for x,y,st,white in [(-3.5,-.5,1.08,1),(-1.5,.5,1.26,0),(.5,-.5,1.09,0),(1.5,1.5,1.24,0),(2.5,-2.5,1,1),(-.5,2.5,1.1,0),(-2.5,2.5,1.12,0)]:
 board.append(lathe('Other chess pawn',[(z*st,r*st) for z,r in pp],(x,y,0),BOX if white else EBON))
a=(-2.5,-3.5,0);bend=(-2.5,-1.5,0);b=(-1.5,-1.5,0)
group=[]
group.append(lathe('Turned Staunton base',base,(0,0,0),BOX))
def curve(name,pts,thick,mat):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=thick;cu.bevel_resolution=3
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for bp,pt in zip(sp.bezier_points,pts):bp.co=pt;bp.handle_left_type='AUTO';bp.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,cu);sc.collection.objects.link(o);return assign(o,mat)
def ell(name,pt,sz,mat,rot=0):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,location=pt);o=bpy.context.object;o.name=name;o.scale=sz;o.rotation_euler[1]=rot
 for f in o.data.polygons:f.use_smooth=True
 return assign(o,mat)
# Hand-carved horse profile, smooth dimensional relief through the cheek and neck.
outline=[(-.32,.38),(-.386,.49),(-.404,.63),(-.38,.78),(-.34,.94),(-.295,1.08),(-.235,1.24),(-.143,1.39),(-.035,1.49),(.073,1.50),(.176,1.44),(.236,1.35),(.302,1.29),(.337,1.227),(.401,1.16),(.489,1.099),(.533,1.034),(.519,.971),(.48,.94),(.422,.935),(.337,.966),(.24,1.004),(.15,1.044),(.098,1.075),(.051,1.082),(.051,1.003),(.122,.897),(.183,.81),(.207,.695),(.184,.589),(.144,.481),(.201,.387)]
def smoothloop(v):
 o=[]
 for i in range(len(v)):
  a,b,c,d=[v[(i+j)%len(v)] for j in (-1,0,1,2)]
  for st in range(3):
   t=st/3
   o.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in (0,1)))
 return o
from scipy.spatial import Delaunay, cKDTree
import numpy as np
p=np.asarray(smoothloop(outline));N=len(p)
def inside(pt):
 x=pt[:,0];z=pt[:,1];ans=np.zeros(len(x),dtype=bool)
 for (x1,z1),(x2,z2) in zip(p,np.roll(p,1,axis=0)):
  if abs(z2-z1)<.0000001: continue
  ans^=((z1>z)!=(z2>z))&(x<(x2-x1)*(z-z1)/(z2-z1)+x1)
 return ans
xx,zz=np.meshgrid(np.arange(-.40,.54,.019),np.arange(.38,1.53,.019))
pts=np.array((xx.flatten(),zz.flatten())).T
pts=pts[inside(pts)]
tree=cKDTree(p)
pts=pts[tree.query(pts)[0]>.013]
pts=np.vstack([p,pts]);tris=Delaunay(pts).simplices;tris=tris[inside(pts[tris].mean(1))]
boundary=tree.query(pts)[0]
x,z=pts.T
width=(.17-.035*np.clip((x-.17)/.33,0,1)+.035*np.clip((.9-z)/.45,0,1))
width+=.052*np.exp(-((x+.004)/.13)**2-((z-1.17)/.125)**2)
width+=.026*np.exp(-((x-.155)/.094)**2-((z-1.35)/.044)**2)
width+=.019*np.exp(-((x+.12)/.14)**2-((z-.79)/.24)**2)
width*=np.sqrt(np.maximum(0,1-np.exp(-boundary/.048)))
verts=[(a,-w,b) for (a,b),w in zip(pts,width)]+[(a,w,b) for (a,b),w in zip(pts,width)]
faces=[tuple(q[::-1]) for q in tris]+[tuple(q+len(pts)) for q in tris]
me=bpy.data.meshes.new('Hand-round carved relief');me.from_pydata(verts,[],faces);me.update()
o=bpy.data.objects.new('Solid carved horse',me);sc.collection.objects.link(o);assign(o,BOX);group.append(o)
for f in me.polygons:f.use_smooth=True
def ear(s):
 vs=[];fs=[];geo=[(1.423,.028,.104,.065,.034),(1.47,.021,.106,.065,.041),(1.51,.009,.111,.056,.038),(1.56,-.007,.124,.048,.031),(1.62,-.034,.136,.028,.017),(1.68,-.058,.145,.007,.006)]
 for z,x,cy,rx,ry in geo:
  for i in range(16):
   phi=math.tau*i/16;vs.append((x+rx*math.cos(phi),s*cy+ry*math.sin(phi),z))
 for j in range(5):
  for i in range(16):fs.append((16*j+i,16*j+(i+1)%16,16*(j+1)+(i+1)%16,16*(j+1)+i))
 fs.append(tuple(range(80,96)));me=bpy.data.meshes.new('Pointed ear');me.from_pydata(vs,[],fs);o=bpy.data.objects.new('Pricked ear',me);sc.collection.objects.link(o);assign(o,BOX);group.append(o)
 for f in me.polygons:f.use_smooth=True
for side in [-1,1]:
 s=side
 ear(s)
 group.append(curve('Ear furrow',[(.020,s*.140,1.477),(-.002,s*.151,1.55),(-.032,s*.155,1.608)],.007,EYE))
 group.append(ell('Cut eye',(.175,s*.172,1.329),(.034,.011,.019),EYE,-.30))
 group.append(curve('Carved brow',[(.124,s*.179,1.348),(.17,s*.183,1.359),(.210,s*.167,1.338)],.012,BOX))
 group.append(ell('Nostril',(.457,s*.119,1.056),(.031,.009,.018),DARK,.28))
 group.append(curve('Muzzle crease',[(.39,s*.131,.991),(.446,s*.121,.981),(.502,s*.099,.992)],.006,DARK))
 group.append(curve('Carved neck stroke',[(-.179,s*.133,1.198),(-.242,s*.153,1.040),(-.221,s*.170,.904),(-.140,s*.171,.759)],.007,EYE))
 # Half-relief mane scallops deliberately hand-worked along the crest.
 for i in range(7):
  z=.72+i*.099;x=-.361+.032*i+(.012*max(i-4,0)**2)
  group.append(curve('Mane lock',[(x+.058,s*.082,z+.09),(x-.019,s*.137,z+.026),(x-.019,s*.160,z-.039)],.021,BOX))
for ob in group:
 ob.location+=Vector(a)
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,p,pt,size,energy,col):
 bpy.ops.object.light_add(type='AREA',location=p);l=bpy.context.object;l.name=n;l.data.energy=energy;l.data.shape='DISK';l.data.size=size;l.data.color=col;aim(l,pt)
light('Warm stage softbox',(-3,-7,8),(-2,-2,0),4.1,680,(1,.83,.65))
light('Rim from chess hall',(1,4,5),(-2,-2,.7),3.4,680,(1,.72,.40))
light('Sky side',(-8,-1,4),(-2,-2,.6),4,175,(.60,.77,1))
bpy.ops.object.camera_add(location=(.6,-12.8,8.9));cam=bpy.context.object
cam.data.type='ORTHO';cam.data.ortho_scale=4.68
aim(cam,(-1.92,-2.85,.45))
sc.camera=cam
bpy.context.view_layer.update()
def proj(p):
 f=world_to_camera_view(sc,cam,Vector(p));return [round(720*f.x,3),round(1280*(1-f.y),3)]
j={'a':proj(a),'bend':proj(bend),'b':proj(b),'up':proj((a[0],a[1],1)),'a2':proj((a[0]+1,a[1],0)),'y2':proj((a[0],a[1]+1,0))}
(R/'coordinates.json').write_text(json.dumps(j))
# Efficient two clean plates; animate the cut-out in an orthographic camera with the same 3-D projection.
for ob in group:ob.hide_render=True
sc.render.filepath=str(R/'board.png')
bpy.ops.render.render(write_still=True)
for ob in group:ob.hide_render=False
for ob in board:ob.hide_render=True
sc.render.film_transparent=True
sc.render.filepath=str(R/'figure.png')
bpy.ops.render.render(write_still=True)
