"""Kinzie Street on August 8, 2004: illustrated bridge section and a neighboring building's view.
Blender 4.3: blender -b -t 2 -P scene.py. East +X; north +Y; boats head south.
Original geometry; models give the relationships, not a surveyed reconstruction.
"""
import bpy,math,random,json,os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from math import sin,cos,pi
D=Path(__file__).resolve().parent;P=D/'plates';P.mkdir(exist_ok=True);rng=random.Random(630)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.max_bounces=3;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=720;s.render.resolution_y=1280;s.render.resolution_percentage=100
s.world.use_nodes=True;wk=s.world.node_tree.nodes['Background'];wk.inputs['Color'].default_value=(.56,.72,.77,1);wk.inputs['Strength'].default_value=.64
def lin(h):
 v=[int(h[i:i+2],16)/255 for i in (0,2,4)];return tuple(((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in v)+(1.,)
def mat(n,h,r=.48,met=0,em=0):
 m=bpy.data.materials.new(n);m.diffuse_color=lin(h);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=lin(h);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=met
 if em:b.inputs['Emission Color'].default_value=lin(h);b.inputs['Emission Strength'].default_value=em
 return m
steel=mat('Galvanized steel','9ea9a6',.42,.65);red=mat('Red oxide steel','7d4232',.42,.48);rust=mat('Dark red girder','653e35',.53,.38);bolt=mat('Rivet caps','aa7961',.33,.56);curb=mat('Limestone coping','b6b0a2',.75);sidewalk=mat('Walkway','8d9189',.78);asphalt=mat('Asphalt','41484b',.90)
blk=mat('Coach charcoal lacquer','222e34',.26,.42);roof=mat('Painted roof','657074',.36,.27);rim=mat('Wheel and window seam','22282a',.45);rubber=mat('Tire rubber','212324',.88);glass=mat('Tinted touring coach glass','2d555e',.17,.70);gl2=mat('Window reflections','59828a',.19,.63);body=mat('Brushed aluminum belt','9faba9',.36,.63);gold=mat('Coach warm pinstripe','bbae88',.45,.35);cabin=mat('Warm hull enamel','e5e2cc',.43,.16);hull=mat('Painted dark green hull','284e4b',.43,.26);deck=mat('Anti slip deck surface','b0ab91',.72,.08);shade=mat('Window frame','a5b2ac',.51,.36);marine=mat('Marine glass','31525b',.24,.50);seat=mat('Green seat backs','517b72',.71,.05);white=mat('Off-white decal','dfdfd4',.52);amber=mat('Amber reflectors','dc9946',.28,.30,.20);lamp=mat('Recess headlamp','eae7cb',.24,.23,.4);wakes=mat('Wake','accfc1',.44);hair=[mat('Hair'+str(i),h,.7)for i,h in enumerate(['553f36','99715a','393c36','b7a183','61493e'])];skins=[mat('Skin'+str(i),h,.65)for i,h in enumerate(['d7ab84','ad8069','825b4d','c99b7e','e1b998'])];clothes=[mat('Shirt'+str(i),h,.76)for i,h in enumerate(['d58f67','647a9b','3e7071','bcb8a1','b47562','bda656','64746a'])]
water=mat('River, muted jade','477a74',.28,.20);nodes=water.node_tree.nodes;links=water.node_tree.links;n=nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=8;n.inputs['Detail'].default_value=3.0;v=nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(1.4,4.8,1);cc=nodes.new('ShaderNodeTexCoord');links.new(cc.outputs['Object'],v.inputs[0]);links.new(v.outputs[0],n.inputs[0]);b=nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.31;b.inputs['Distance'].default_value=.055;links.new(n.outputs['Fac'],b.inputs['Height']);links.new(b.outputs['Normal'],nodes.get('Principled BSDF').inputs['Normal'])
G={k:[]for k in ['city','deck','near','bus','boat','camobj','cut']};mode='city';parent=None
def reg(o):
 G[mode].append(o)
 if parent:o.parent=parent
 return o
def mesh(n,vs,fs,m):
 me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(n,me);s.collection.objects.link(o);me.materials.append(m);return reg(o)
def box(n,x,y,z,dx,dy,dz,m,r=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=bpy.context.object;o.name=n
 for v in o.data.vertices:v.co.x*=dx;v.co.y*=dy;v.co.z*=dz
 o.data.materials.append(m)
 if r:
  a=o.modifiers.new('Rolled edges','BEVEL');a.width=r;a.segments=3;o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return reg(o)
def post(n,a,b,r,m,verts=12):
 p=Vector(a);q=Vector(b);v=q-p;bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=v.length,location=(p+q)*.5);o=bpy.context.object;o.name=n;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return reg(o)
def oval(n,p,sc,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,location=p,radius=1);o=bpy.context.object;o.name=n;o.scale=sc;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return reg(o)
def wire(n,points,r,m):
 cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=2;q=cu.splines.new('POLY');q.points.add(len(points)-1)
 for v,p in zip(q.points,points):v.co=(*p,1)
 o=bpy.data.objects.new(n,cu);s.collection.objects.link(o);cu.materials.append(m);return reg(o)
def batch(n,boxes,m):
 # Large banks of architectural details as a single static mesh.
 v=[];f=[]
 for x,y,z,dx,dy,dz in boxes:
  a=len(v);v.extend([(x+dx*i/2,y+dy*j/2,z+dz*k/2)for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]])
  f.extend([tuple(a+i for i in face) for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,4,7,3),(1,2,6,5)]])
 return mesh(n,v,f,m)
def beam(n,a,b,w,h,m):
 p,q=Vector(a),Vector(b);d=q-p;o=box(n,*((p+q)*.5),w,h,d.length,m);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
def empty(n):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);return o
# Water and opposite-bank masonry in the background. Their low-contrast palette
# leaves the coach, deck section and cream boat as the highest contrast objects.
WZ=-2.38;DZ=1.42
box('Chicago River',0,0,WZ-.06,34,55,.12,water)
for x in [-6.5,6.5]:
 box('River pier',x,7.4,-.40,1.35,21,4.04,curb,.055);box('Riverwalk',x,7.4,1.67,1.66,21,.19,sidewalk,.04)
for ix,(x,y,w,h,cl) in enumerate([(-7,6.3,2.5,4.2,'9b8471'),(-6.2,10,3.2,6.0,'8a7770'),(-2.5,14.5,2.2,7.5,'859697'),(1.1,16.8,3.2,8.3,'888d88'),(4.2,14.1,2.2,6.7,'858c90'),(7,7.8,3.2,6.7,'b0a193'),(-9,13.8,3.3,8.1,'9faaa5'),(8,13,2.8,9.4,'889e9d'),(-5.3,18,2.0,10.9,'8aa1a0'),(11,11.2,3.6,6.3,'b49d8c'),(-10.5,2.5,2.8,4.7,'a48472')]):
 m=mat('Building '+str(ix),cl,.78);b0=1.64 if abs(x)>5 else -1.2;depth=1.8+rng.random()
 box('City architecture',x,y,b0+h/2,w,depth,h,m,.045)
 frame=mat('Sky reflections '+str(ix),['788c8c','7a8888','7e9090'][ix%3],.38,.22);bars=[]
 cols=max(3,round(w/.40));rows=int(h/.5)
 for yy in range(rows):
  for xx in range(cols):
   ax=x-w/2+(xx+.5)*w/cols;az=b0+.38+yy*.49
   bars.append((ax,y-depth/2-.018,az,w/cols*.68,.035,.285))
 for j in range(rows):
  for k in range(max(3,round(depth/.43))):
   yy=y-depth/2+(k+.5)*depth/max(3,round(depth/.43))
   for sg in [-1,1]:bars.append((x+sg*(w/2+.013),yy,b0+.38+j*.49,.035,.245,.285))
 for j in range(1,rows,3):bars.append((x,y-depth/2-.035,b0+j*.49,w+.035,.08,.047))
 batch('City fenestration',bars,frame);box('Cornice',x,y,b0+h+.023,w+.10,depth+.09,.09,m,.022)
# Exposed road grating: orthogonal bearing bars and alternating thin diagonals.
mode='deck';xs=6.0;ys=1.14
batch('Transverse bearing bars',[(i*.121,0,DZ-.023,.019,2.34,.056)for i in range(-49,50)],steel)
batch('Longitudinal bars',[(0,j*.134,DZ-.030,12,.017,.057)for j in range(-8,9)],steel)
diag_v=[];diag_f=[]
for i in range(-49,49):
 for j in range(-8,8):
  x=i*.121;y=j*.134;r=.005
  a=(x,y)if (i+j)%2 else(x,y+.134);b=(x+.121,y+.134)if(i+j)%2 else(x+.121,y);kk=len(diag_v)
  diag_v.extend([(a[0]-r,a[1],DZ-.006),(a[0]+r,a[1],DZ-.006),(b[0]+r,b[1],DZ-.006),(b[0]-r,b[1],DZ-.006)]);diag_f.append((kk,kk+1,kk+2,kk+3))
mesh('Zig-zag cross bars',diag_v,diag_f,steel)
for x in [i*.62 for i in range(-9,10)]:
 box('Floor stringer',x,0,DZ-.187,.075,2.88,.22,rust)
for y in [1.27,-1.27]:
 mode='deck' if y>0 else 'near'
 box('Steel fascia',0,y,DZ-.16,12,.12,.34,red,.012)
 box('Upper flange',0,y,DZ-.027,12,.19,.043,bolt,.011)
 box('Lower flange',0,y,DZ-.31,12,.17,.052,rust,.008)
 for xx in [i*.45 for i in range(-13,14)]:
  box('Vertical stiffener',xx,y-.067,DZ-.16,.055,.026,.28,rust)
  for zz in [-.25,-.07]:oval('Rivet',(xx,y-.09,DZ+zz),(.025,.012,.025),bolt)
 # A cut into the near sidewalk & railing exposes the grate and the gap
 # between roadway and boat; far railing stays complete.
 for xa,xb in ([(-6,6)] if y>0 else [(-6,-2.12),(2.36,6)]):
  mid=(xa+xb)/2;span=xb-xa;nn=max(1,round(span/.58));yy=y+(.19 if y>0 else -.19)
  box('Cutaway catwalk',mid,yy,DZ+.012,span,.48,.10,sidewalk,.012)
  for h in [.31,.51]:box('Period bridge rail',mid,yy,DZ+h,span,.056,.051,red,.009)
  for j in range(nn+1):box('Rail post',xa+span*j/nn,yy,DZ+.26,.052,.060,.50,red,.009)
mode='bus';bus=empty('Tour coach moving east');parent=bus;Z=DZ
# Smooth-sided touring coach. Full front glazing, luggage bay doors and paired rear axles.
box('Cabin shell',0,0,Z+.866,4.58,1.025,1.18,blk,.18)
box('Belt and lower shell',0,0,Z+.534,4.54,1.029,.57,body,.12)
box('Roof crown',0,0,Z+1.451,4.36,1.003,.113,roof,.056)
for x in [-.72,.45]:
 box('Air conditioning pod',x,0,Z+1.552,.79,.65,.15,body,.06)
 batch('Air inlet slots',[(x+.042*j,0,Z+1.630,.018,.43,.007)for j in range(-6,7)],rim)
for sg in [-1,1]:
 y=sg*.518
 # a curved continuous windscreen is rendered with its flush two-piece glass
 for j in range(7):
  x=-1.87+.513*j
  box('Smoked passenger window',x,y,Z+1.110,.475,.020,.425,glass if j%3 else gl2,.036)
 for x in [-1.88,-.58,.04,.65]:
  box('Lower luggage hatch',x,y*.997,Z+.525,.49,.025,.282,body,.024)
  box('Recessed luggage handle',x+.142,y*1.025,Z+.612,.095,.011,.030,rim,.005)
 for h in [.42,.456,.492]:box('Coach ribbed siding',-.28,y*.999,Z+h,3.95,.025,.010,shade,.005)
 for h in [.757,.785]:box('Coach pinstripe',0,y*1.006,Z+h,4.27,.017,.018,gold,.004)
 box('Driver window',1.70,y,Z+1.108,.37,.022,.43,gl2,.032)
 # A faint silhouette is visible through just the driver's window.
 if sg==-1:
  shadeglass=mat('Driver behind tinted glass','364348',.35,.25)
  oval('Driver head silhouette',(1.74,-.539,Z+1.18),(.052,.008,.061),shadeglass)
  oval('Driver shoulders',(1.70,-.539,Z+1.062),(.074,.009,.078),shadeglass)
  wire('Pale reflected sky',[(1.55,-.541,Z+1.285),(1.62,-.541,Z+1.3)],.006,body)
 # entry front, understated body graphics
 for xx in [1.90,2.06]:box('Passenger door glass',xx,y*1.002,Z+.90,.132,.018,.778,glass,.021)
 wire('Body accent sweep',[(-2.05,y*1.028,Z+.65),(-.65,y*1.025,Z+.62),(.37,y*1.025,Z+.76),(1.14,y*1.025,Z+.80)],.017,blk)
 box('Door threshold',1.989,y*1.012,Z+.453,.335,.026,.055,rim,.015)
 for xx in [-2.03,-.86,.58,1.95]:box('Amber side reflector',xx,y*1.011,Z+.752,.070,.019,.033,amber,.012)
 for k in [-1.55,-.97,1.44]:
  post('Tire',(k,sg*.421,Z+.28),(k,sg*.551,Z+.28),.277,rubber,40)
  post('Recessed wheel',(k,sg*.552,Z+.28),(k,sg*.564,Z+.28),.184,steel,40)
  post('Metal hubcap',(k,sg*.565,Z+.28),(k,sg*.582,Z+.28),.100,body,30)
  for u in range(7):
   a=u*2*pi/7;oval('Hub stud',(k+.134*cos(a),sg*.572,Z+.28+.134*sin(a)),(.020,.011,.020),rim)
 a=(2.00,sg*.49,Z+1.33);b=(2.10,sg*.669,Z+1.30);wire('Mirror arm',[a,b,(2.16,sg*.685,Z+1.20)],.017,steel)
 box('Side mirror',2.16,sg*.688,Z+1.168,.088,.082,.168,blk,.028)
for sg in [-1,1]:
 box('Front windshield',2.273,sg*.225,Z+1.105,.040,.428,.43,gl2,.045)
 box('Twin headlamps',2.279,sg*.330,Z+.602,.043,.17,.078,lamp,.022)
 box('Rear red lamp',-2.274,sg*.409,Z+.559,.050,.07,.143,red,.014)
box('Front bumper',2.281,0,Z+.417,.059,.78,.100,steel,.032)
box('Underbody',-.04,0,Z+.251,3.74,.60,.096,rim,.035)
# Boat. Successive marine cross-sections make a pointed bow (south) and rounded transom.
mode='boat';parent=None;boat=empty('Sightseeing boat moving south');parent=boat
sections=[(-3.86,.025),(-3.60,.39),(-3.28,.65),(-2.75,.87),(-2.24,.96),(-1.52,1.0),(1.49,1.0),(2.42,.96),(2.95,.85),(3.20,.64),(3.30,.34)]
def boat_shell(name,sec,levels,m,m2=None):
 vs=[]
 for yy,r in sec:
  for zz,k in levels:vs.append((-r*k,yy,WZ+zz))
  for zz,k in reversed(levels):vs.append((r*k,yy,WZ+zz))
 N=2*len(levels);faces=[];band=[]
 for i in range(len(sec)-1):
  for j in range(N):
   faces.append((i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j));band.append(j)
 faces.extend([tuple(range(N-1,-1,-1)),tuple((len(sec)-1)*N+j for j in range(N))]);o=mesh(name,vs,faces,m)
 if m2:
  o.data.materials.append(m2)
  for p,j in zip(o.data.polygons,band):p.material_index=1 if j in (1,N-3) else 0
 return o
boat_shell('Hull and waterline',sections,[(-.07,.67),(.11,.91),(.34,1.0),(.39,1.0)],hull,cabin)
boat_shell('Tour deck',[(y*.96,r*.995)for y,r in sections],[(.38,1),(.426,1)],deck)
cabsecs=[(-3.06,.32),(-2.83,.65),(-2.46,.84),(-2.23,.90),(2.20,.90),(2.55,.83),(2.81,.64),(2.92,.32)]
boat_shell('Lower enclosed cabin',cabsecs,[(.405,.99),(.96,1.0),(1.006,.99)],cabin)
for sg in [-1,1]:
 for j in range(11):
  y=-2.11+.42*j;rad=.900 if abs(y)<2.19 else .87
  box('Saloon casement',sg*(rad+.008),y,WZ+.71,.028,.325,.361,shade,.051);box('Rounded window glass',sg*(rad+.030),y,WZ+.724,.018,.273,.288,marine,.043)
 for j in [-1,0,1]:
  box('Front cabin windows',j*.22,-3.079,WZ+.713,.175,.037,.284,marine,.025)
# Open promenade above the enclosed saloon; green stanchions, white edge and seat rows.
boat_shell('Open upper deck',[(yy*1.005,rr*1.028)for yy,rr in cabsecs],[(1.008,1),(1.069,1)],cabin)
for sg in [-1,1]:
 rm=sg*.91
 for y in [i*.36 for i in range(-6,7)]:post('Open-deck rail upright',(rm,y,WZ+1.06),(rm,y,WZ+1.346),.017,hull,10)
 for hh in [1.174,1.334]:
  wire('Handrail',[(sg*r*1.01,y,WZ+hh)for y,r in cabsecs],.017,steel)
 for y in [-2.90,2.78]:wire('End handrail',[(-.65,y,WZ+1.33),(.65,y,WZ+1.33)],.016,steel)
# Short pilothouse, the remaining upper deck stays visibly open.
box('Pilothouse',0,-2.42,WZ+1.333,1.27,.65,.527,cabin,.074)
for sg in [-1,1]:box('Pilothouse glazing',sg*.63,-2.40,WZ+1.416,.028,.46,.242,marine,.039)
box('Bridge front glazing',0,-2.743,WZ+1.423,1.08,.04,.248,marine,.034);box('Pilothouse roof',0,-2.42,WZ+1.61,1.38,.77,.07,cabin,.036)
for jy in range(7):
 y=-1.77+jy*.548
 for ix,x in enumerate([-.64,-.31,.31,.64]):
  box('Seat',x,y,WZ+1.145,.265,.251,.077,seat,.040);box('Seat back',x,y+.12,WZ+1.222,.266,.061,.179,seat,.035)
  if (ix+jy)%6==1:continue
  clothing=clothes[(ix*3+jy)%len(clothes)];sk=skins[(ix+jy*2)%len(skins)];hr=hair[(ix*2+jy)%len(hair)];h=1.337+rng.uniform(-.024,.02)
  oval('Passenger torso',(x,y,WZ+h),(.073,.067,.142),clothing)
  oval('Passenger head',(x,y-.008,WZ+h+.182),(.062,.058,.077),sk)
  oval('Hair',(x,y+.008,WZ+h+.223),(.062,.055,.035),hr)
  # elbows rest on the lap; the group is sightseeing, not posing.
  for sign in [-1,1]:wire('Sleeve',[(x+sign*.05,y,WZ+h+.065),(x+sign*.092,y-.040,WZ+h-.023),(x+sign*.04,y-.091,WZ+h-.067)],.027,clothing)
# wake edges are bound to the hull, tapering outward at the stern.
for sg in [-1,1]:
 for j in range(3):wire('Wake ribbon',[(sg*(.25+.05*j),-3.73,WZ+.023),(sg*(.79+.04*j),-2.92,WZ+.034),(sg*(1.08+.05*j),-1.78,WZ+.024),(sg*(1.20+.11*j),.25,WZ+.023),(sg*(1.43+.15*j),2.48,WZ+.021),(sg*(1.80+.15*j),3.86,WZ+.018)],.009+j*.003,wakes)
# Adjacent-building security camera, early 2000s weather housing.
mode='camobj';parent=None
masonry=mat('Sandstone edge','a59782',.73);housing=mat('Old camera weather shield','c5c9b7',.46,.23);lens=mat('Camera glass','253c43',.15,.75)
box('Neighboring window pier',-5.34,-1.35,2.21,1.05,1.45,5.16,masonry,.04)
box('Window cap',-5.34,-1.35,4.83,1.20,1.57,.14,curb,.035)
post('Wall bracket',(-5.02,-2.07,4.51),(-4.52,-2.65,4.51),.073,steel);post('Camera swivel',(-4.52,-2.65,4.51),(-4.52,-2.65,4.72),.075,steel)
wire('Cable sheath',[(-5,-2.09,4.04),(-5,-2.15,4.42),(-4.72,-2.54,4.43),(-4.50,-2.64,4.60)],.031,rim)
# aim the security camera from this building toward the visible section of roadway.
cv=Vector((1,.32,-.36)).normalized();origin=Vector((-4.45,-2.64,4.80));rot=cv.to_track_quat('X','Z')
for n,off,dim,material in [('Camera body',0,(.77,.38,.32),housing),('Rain hood',.058,(.88,.43,.085),sidewalk),('Lens front',.389,(.037,.23,.16),lens)]:
 pp=origin+cv*off;zz=.179 if n=='Rain hood'else 0;o=box(n,pp.x,pp.y,pp.z+zz,*dim,material,.037);o.rotation_euler=rot.to_euler()
# A steel-blue daylight key with warm reflections from the neighboring brickwork.
def light(n,p,t,en,c,size):
 bpy.ops.object.light_add(type='AREA',location=p);o=bpy.context.object;o.name=n;o.data.energy=en;o.data.color=c;o.data.size=size;o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
light('Southwest sunlight',(-5,-7,11),(0,0,0),2200,(1,.86,.65),6.1);light('Skylight',(2,2,9),(0,0,.3),1300,(.73,.89,1),7.4);light('River bounce',(2,-4,-.65),(0,0,1.1),180,(.66,.86,.88),5.4)
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.type='ORTHO'
views={'bridge_model':((6.0,-13.7,5.00),(0,0,-.10),8.85),'camera_model':((-8.7,-10.7,10.25),(-.40,-.12,1.55),9.3)}
def view(name):
 pos,look,lenssize=views[name];cam.location=pos;cam.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=lenssize;bpy.context.view_layer.update()
def proj(point):
 p=world_to_camera_view(s,cam,Vector(point));return (round(p.x*720,3),round((1-p.y)*1280,3))
def enable(items):
 for group,objects in G.items():
  for o in objects:o.hide_render=group not in items
def render(target,groups,trans=False,draw=None):
 enable(groups);s.render.film_transparent=trans;s.render.image_settings.file_format='PNG'if trans else'JPEG';s.render.image_settings.color_mode='RGBA'if trans else'RGB'
 if not trans:s.render.image_settings.quality=94
 s.render.filepath=str(P/target);bpy.ops.render.render(write_still=True)
# Identical physical projection for objects and the animated drops.
coords={}
for key in views:
 view(key);coords[key]={n:proj(p)for n,p in {'origin':(0,0,0),'x':(1,0,0),'y':(0,1,0),'z':(0,0,1),'tank':(-.38,-.40,DZ+.30),'deck':(-.38,-.40,DZ),'boatdeck':(0,0,WZ+1.07),'camera':(-4.09,-2.54,4.65)}.items()}
(D/'projection.json').write_text(json.dumps(coords,indent=1))
which=os.environ.get('BRIDGE_PLATES','all')
for key in views:
 view(key);bus.location=(0,-.36,0);boat.location=(0,0,0)
 plan=[('base',['city','deck'],False),('bus',['bus'],True),('boat',['boat'],True),('near',['near'],True)] if key=='bridge_model' else [('base',['city','deck','near','camobj'],False),('bus',['bus'],True),('boat',['boat'],True)]
 for suffix,g,tr in plan:
  if which!='all' and suffix not in which.split(',') and key+'_'+suffix not in which.split(','):continue
  render(key+'_'+suffix+('.png' if tr else '.jpg'),g,tr)
