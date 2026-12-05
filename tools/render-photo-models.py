"""Photo-derived Blender catalogue models. Sources are actual published KUMO photos.
Measured features are projected silhouette ratios; depth, hidden contours and body
physical dimensions are estimates. For matched SP standards only T/E/I-min/H/P
reference interface is numeric-verified. No manufacturing or fit claims.
"""
from pathlib import Path
import bpy,math,json,runpy,sys
from mathutils import Vector
from collections import deque
root=Path(__file__).resolve().parents[1]
refdata=json.loads((root/'photo-data.json').read_text(encoding='utf-8'));tech=json.loads((root/'technical-data.json').read_text(encoding='utf-8'))
refs={x['id']:x for x in refdata['profiles']}
standards={x['id']:x for x in tech['standards'].values()}
helper=runpy.run_path(str(root/'tools'/'render-technical.py'),run_name='pm_technical_base')
lathe=helper['lathe'];mesh=helper['mesh'];material=helper['material'];neck=helper['neck'];clean_scene=helper['clean_scene'];mm=.001
models=root/'assets'/'models';renders=root/'assets'/'renders';blends=root/'assets'/'technical';blends.mkdir(exist_ok=True)
palette={'white':(.92,.94,.94,1),'clear':(.90,.96,.99,1),'natural':(.88,.92,.94,1),'black':(.025,.033,.038,1),'blue':(.026,.11,.66,1),'yellow':(.99,.73,.025,1),'red':(.67,.03,.035,1),'green':(.08,.52,.2,1),'teal':(.016,.57,.70,1),'purple':(.29,.10,.51,1),'bluewhite':(.91,.93,.94,1),'redwhite':(.91,.93,.94,1),'yellowwhite':(.91,.91,.82,1),'blacknatural':(.045,.053,.05,1)}
source_volume={0:10000,1:100,2:250,3:500,4:500,5:1000,6:1000,7:750,8:750,9:500,10:250,11:500,12:1000,13:1000,14:1500,15:2000,16:5500,17:1000,18:500,19:500,20:750,21:750,22:1000,23:1000,24:3000,25:5000,26:5000,45:500}
# Explicit neck/shoulder cutoffs traced from reviewed side/front silhouettes.
neck_cut={1:.84,2:.85,3:.89,4:.875,5:.91,6:.91,9:.91,17:.88,45:.875}
def dims_from_photo(p,r,st):
 ratio=r['projectedRatio'];prof=r['profile'];rid=r['id'];volume=p.get('volume') or source_volume.get(rid,500)
 if st and r.get('photoThread') in ('28/410','24/410','18/415'):
  crest=sorted(b-a for z,a,b in prof if .922<z<.978);neck_frac=crest[max(0,int(.80*(len(crest)-1)))] if crest else .4
  # Anchor silhouette scale to reference finish on source photo, not another SKU's smaller finish.
  photo_st=tech['standards'][r['photoThread']];W=photo_st['T']/max(.16,neck_frac);H=W/ratio
  volratio=(volume/source_volume.get(rid,volume))**(1/3);W*=volratio;H*=volratio
 elif p['category']=='Dózy':
  # Nominal 100 mm interface is not an exact diameter definition; do not claim measured scale.
  # Use nominal volume and silhouette, normalized.
  shape=sum(math.pi*((b-a)/2)**2 for z,a,b in prof)/len(prof)
  W=(volume*1000*ratio/max(.08,shape))**(1/3);H=W/ratio
 else:
  sy=.66 if rid in (7,8,9,45) else 1
  shape=sum(math.pi*((b-a)/2)**2 for z,a,b in prof)/len(prof)*sy
  W=(volume*1000*ratio/max(.035,shape))**(1/3);H=W/ratio
 return W,H
def profile_body(p,r,m,st=None):
 rid=r['id'];W,H=dims_from_photo(p,r,st);rows=r['profile'];ellipse=.62 if rid in (7,8,9) else .73 if rid==45 else 1
 asymmetric=rid in (7,8,9)
 # actual silhouette radii and centres: every row measured from source, with minor smoothing.
 points=[]
 cutoff=neck_cut.get(rid,r['neckBase']) if st else 1.0
 for z,lo,hi in rows:
  if z>cutoff:break
  radius=max(.25,(hi-lo)*W/2)
  if not st and p.get('thread')=='42 mm' and r.get('photoThread')=='28/410':
   # Same Belinda body photo, visibly enlarge nominal opening; profile itself is not documented.
   radius*=1+.50*max(0,min(1,(z-.86)/.055))
  center=(lo+hi-1)*W/2 if asymmetric else 0
  ys=ellipse+(1-ellipse)*max(0,min(1,(z-.78)/.20))
  if p['category']=='Dózy':
   # The photographed jar is oblique; suppress a tiny detached reflection at the bottom.
   if z<.025:radius=max(radius,W*.37)
   ys=1
  points.append((radius,z*H,center,ys))
 if not points:raise ValueError('Missing photo contour')
 if st:
  # Attach metrically controlled reference finish to the photographed shoulder.
  h=H*cutoff;cx=points[-1][2];R=st['E']/2
  points.append((R,h,cx,1))
  innerR=st['Imin']/2
 else:
  h=H;cx=points[-1][2]
  if len(points)>4:
   # top of photographed bottle is an ellipse projected in camera; make actual ring open
   # and keep radius from median of the last visible body/neck section rather than tiny top highlight.
   top=[x[0] for x in points[-7:-2]]
   points[-1]=(max(points[-1][0],min(top)),h,cx,1)
  R=points[-1][0];innerR=max(.2,R*.72)
 # visual cavity, decorative thickness only, not measured.
 wall=max(.25,W*(.004 if p['color']=='clear' else .012))
 outer=[(0,0,0,ellipse)]+points
 inner=[(innerR,h,cx,1)]
 inner.extend([(max(.09,R-wall),max(wall,z),x,ys) for R,z,x,ys in reversed(points[:-1])])
 inner.append((0,wall,0,ellipse))
 b=lathe('Photo traced body profile',outer+inner,m,True)
 b['reference_photo']=r['photo'];b['projected_ratio']=r['projectedRatio'];b['status']='Photo-derived silhouette; physical body dimensions and depth estimated';b['source_view']=r['view']
 if rid in (18,20,23) or 'se zoubkem' in p.get('thread',''):
  # Visually distinct safety collar teeth; number/size are not specified by supplier.
  z=H*.855;rr=W*.47
  for i in range(18):
   th=i*math.tau/18
   cube('Illustrative collar tab',(rr*math.cos(th),rr*math.sin(th),z),(W*.031,W*.019,W*.025),m,bevel=W*.004,rot=th)
 if not st and rid in (10,11,12):
  # Documented two-start interface. Pitch, flank, radii and exact shape not documented.
  # Preserve visual double helical ridges based on neck projection, not tooling.
  rr=max(x[0] for x in points[-16:-3])*.92;nh=H*.105
  for start in range(2):
   pts=[(rr*math.cos(t*math.tau*1.1+start*math.pi),rr*math.sin(t*math.tau*1.1+start*math.pi),H-nh*.80+nh*.62*t) for t in [i/120 for i in range(121)]]
   curve('Photo-derived 2-start visual ridge',pts,max(.32,W*.008),m)
 if st:
  n,actual=neck(st,m,(cx,0,h));return [b]+n,actual
 return [b],None
def cube(name,loc,dim,m,bevel=1,rot=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=tuple(x*mm for x in loc));o=bpy.context.object;o.name=name;o.dimensions=tuple(x*mm for x in dim);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.rotation_euler.z=rot;o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Photo contour fillet','BEVEL');b.width=bevel*mm;b.segments=4
 o.modifiers.new('Visual normals','WEIGHTED_NORMAL');return o
def cylinder(name,loc,r,h,m,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r*mm,depth=h*mm,location=tuple(x*mm for x in loc),rotation=rot);o=bpy.context.object;o.name=name;o.data.materials.append(m);b=o.modifiers.new('Rounded photo edge','BEVEL');b.width=min(r*.08,h*.13)*mm;b.segments=3
 for p in o.data.polygons:p.use_smooth=True
 return o
def curve(name,pts,r,m,cyclic=False):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=12;c.bevel_depth=r*mm;c.bevel_resolution=4;s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,co in zip(s.points,pts):p.co=(*[x*mm for x in co],1)
 s.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);return o
def canister(p,r,m):
 # Source is 3/4 perspective; shaped rectangular body, apparent shoulder and integrated handle.
 volume=p['volume'] or 5000;scale=(volume*1000)**(1/3);W=scale*1.08;D=W*.68;H=scale*1.40
 # build actual rounded rectangular cross-sections, sloped shoulder to forward neck.
 v=[];f=[];n=112
 profile=[(.91,0,0,.40),(.99,H*.035,0,.40),(1,H*.12,0,.40),(1,H*.63,0,.40),(.98,H*.72,0,.44),(.86,H*.81,-W*.04,.48),(.59,H*.89,-W*.12,.65),(.20,H*.94,-W*.27,1.0)]
 for radius,z,shift,power in profile:
  for i in range(n):
   a=i*math.tau/n;x=math.copysign(abs(math.cos(a))**power,math.cos(a))*W/2*radius+shift;y=math.copysign(abs(math.sin(a))**power,math.sin(a))*D/2*radius
   v.append((x*mm,y*mm,z*mm))
 for j in range(len(profile)-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 f.append(tuple(reversed(range(n))));f.append(tuple((len(profile)-1)*n+i for i in range(n)))
 o=mesh('Photo-inspired rounded canister body and shoulder',v,f,m)
 # neck with visible source threads and open bore; BER interface dimensions are not verified.
 rr=W*.105;nx=-W*.27;nz=H*.94
 lathe('Photo-derived canister neck',[(rr,0,0,1),(rr,H*.105,0,1),(rr*.73,H*.105,0,1),(rr*.73,0,0,1)],m,True,(nx,0,nz))
 for i in range(3):
  pts=[(nx+rr*math.cos(a),rr*math.sin(a),nz+H*.02+i*H*.025) for a in [k*math.tau/96 for k in range(96)]];curve('Visual neck ridge',pts,W*.009,m,True)
 # Integral arch and aperture, matching visible canister silhouette. Rounded broad bars.
 pts=[(-W*.02,0,H*.87),(W*.035,0,H*1.03),(W*.12,0,H*1.09),(W*.34,0,H*1.10),(W*.40,0,H*1.02),(W*.40,0,H*.87)]
 curve('Integrated hand grip with opening',pts,W*.066,m)
 o['reference_photo']=r['photo'];o['status']='3/4 photograph; width-depth ratio and hidden surfaces estimated'
 return [o],None
def hull(p,r,m):
 # Inflate the measured binary silhouette preserving the visible handle/trigger cutouts.
 # Depth is inferred, not measured. Quads create true volume and front/back surfaces.
 mask=r['mask'];h=len(mask);w=len(mask[0]);ratio=r['projectedRatio']
 H=(p.get('volume',0)*1000)**(1/3)*1.5 if p.get('volume') else 105.0
 W=H*ratio;depth=W*(.30 if r['id']==16 else .15)
 dist=[[0 if not mask[y][x] else 10000 for x in range(w)] for y in range(h)];q=deque()
 for y in range(h):
  for x in range(w):
   if not mask[y][x] or y in (0,h-1) or x in (0,w-1):
    dist[y][x]=0;q.append((x,y))
 while q:
  x,y=q.popleft()
  for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
   nx=x+dx;ny=y+dy
   if 0<=nx<w and 0<=ny<h and dist[ny][nx]>dist[y][x]+1:
    dist[ny][nx]=dist[y][x]+1;q.append((nx,ny))
 v=[];f=[];lookup={}
 def vertex(x,y,side):
  k=(x,y,side)
  if k not in lookup:
   d=max(dist[min(max(y+dy,0),h-1)][min(max(x+dx,0),w-1)] for dx,dy in ((0,0),(-1,0),(0,-1),(-1,-1)))
   d=depth*(.10+.90*min(1,(d/max(2,w*.20))**.5))
   lookup[k]=len(v);v.append(((x/w-.5)*W*mm,side*d*mm,(1-y/h)*H*mm))
  return lookup[k]
 for y in range(h):
  for x in range(w):
   if not mask[y][x]:continue
   co=[(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
   a=[vertex(i,j,-1) for i,j in co];b=[vertex(i,j,1) for i,j in co]
   f.extend([tuple(reversed(a)),tuple(b)])
   for j,(nx,ny) in enumerate(((x,y-1),(x+1,y),(x,y+1),(x-1,y))):
    if not(0<=nx<w and 0<=ny<h) or not mask[ny][nx]:f.append((a[j],a[(j+1)%4],b[(j+1)%4],b[j]))
 o=mesh('Actual projected silhouette visual hull',v,f,m);o['reference_photo']=r['photo'];o['projection_ratio']=ratio;o['status']='Measured 2D silhouette; unknown depth inferred'
 mod=o.modifiers.new('Smooth traced pixel contour','SMOOTH');mod.factor=.36;mod.iterations=2
 if r['id']==27 and p['color'] in ('bluewhite','redwhite'):
  accent=material('Catalogue nozzle and trigger accent',palette['blue' if p['color']=='bluewhite' else 'red'])
  o.data.materials.append(accent)
  for face in o.data.polygons:
   center=face.center
   # Mixed-color catalogue variant; accent placement is visual, not manufacturer's dimensional specification.
   if (center.x < -W*.30*mm and center.z>H*.66*mm) or (center.x < -W*.15*mm and H*.26*mm<center.z<H*.65*mm):
    face.material_index=1

 # preserve photographed collar in trigger side; model as actual ribbed collar rather than flat plate.
 if r['id']==27:
  rr=W*.16;z=H*.37;cx=W*.035
  cap_profile=[(rr*.94,z-H*.16),(rr,z-H*.13),(rr,z+H*.10),(rr*.95,z+H*.12)]
  cap('Photo trigger ribbed collar',cap_profile,m,True,origin=(cx,0,0),ridges=42)
 return [o],None
def cap(name,prof,m,closed=True,origin=(0,0,0),ridges=0):
 # lathe with actual distinct grip / tamper ring; internal profile remains visual only.
 n=160;v=[];f=[]
 for rr,z in prof:
  for i in range(n):
   a=i*math.tau/n;mod=1+(.012*math.cos(a*ridges) if ridges and rr>max(r for r,z in prof)*.80 else 0)
   v.append(((origin[0]+rr*mod*math.cos(a))*mm,(origin[1]+rr*mod*math.sin(a))*mm,(origin[2]+z)*mm))
 nr=len(prof)
 for j in range(nr-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 if closed:
  f.append(tuple(reversed(range(n))));f.append(tuple((nr-1)*n+i for i in range(n)))
 return mesh(name,v,f,m)
def manual(p,r,m):
 rid=r['id'];title=p['title'];t=p.get('thread','')+' '+title
 m2=material('Visual accent',palette.get('blue' if p['color']=='bluewhite' else 'red' if p['color']=='redwhite' else 'yellow' if p['color']=='yellowwhite' else p['color'],palette['white']))
 if rid==29:
  # photographed BER48 carry handle: circular ring, rectangular loop and hinge arms.
  R=25;curve('Photo carry ring',[(R*math.cos(i*math.tau/120),R*math.sin(i*math.tau/120),10) for i in range(120)],3.5,m,True)
  curve('Photo rectangular hand loop',[(-17,-19,10),(-26,-31,9),(-26,-60,8),(26,-60,8),(26,-31,9),(17,-19,10)],3.4,m,False)
  for i in range(10):a=i*math.tau/10;cube('Visual ring retention rib',(R*.86*math.cos(a),R*.86*math.sin(a),11),(2.5,3.5,4.5),m,.5,a)
  return [],None
 if rid==28:
  # The image shows the full pump with long narrow stem; use measured projected H/W.
  W=32;H=W/max(.08,r['projectedRatio']);top=H
  cylinder('Photo dip tube',(0,0,H*.43),1.25,H*.86,m)
  cap('Pump screw collar',[(15,H*.83),(16,H*.84),(16,H*.91),(14.8,H*.925)],m,True,ridges=43)
  cylinder('Pump actuator stem',(0,0,H*.94),4.0,H*.07,m)
  cube('Photo actuator with nozzle',(5,0,H*.985),(31,13,6.2),m2,.9)
  return [],None
 # Caps modeled individually, distinguishing photographed style. Diameter is visual scale.
 D=51 if rid==43 else 40 if rid in (30,31,33,37) else 34 if rid in (34,35,42) else 31
 R=D/2
 if rid==35:
  prof=[(R*.93,0),(R,.025*D),(R,.22*D),(R*.94,.26*D),(R*.78,.28*D),(R*.78,.53*D),(R*.72,.56*D),(R*.37,.58*D),(R*.28,.79*D),(R*.18,.82*D)]
  cap('Photo LIGHT stepped closure',prof,m,True,ridges=58);return [],None
 if rid==34:
  prof=[(R*.92,0),(R,.04*D),(R,.17*D),(R*.89,.22*D),(R*.77,.25*D),(R*.76,.46*D),(R*.65,.50*D),(R*.48,.62*D),(R*.40,.78*D),(R*.33,.79*D)]
  cap('Photo FM595 stepped closure',prof,m,True,ridges=52);return [],None
 if rid==42:
  cap('Photo pour-cap collar',[(R*.88,0),(R,.05*D),(R,.24*D),(R*.86,.31*D)],m,True,ridges=50)
  cap('Photo pouring spout',[(R*.48,.30*D),(R*.46,.62*D),(R*.32,.78*D),(R*.25,.79*D),(R*.24,.6*D),(R*.27,.30*D)],m,False)
  return [],None
 if rid==40:
  # Published collage depicts the hinged cap both open and closed. Model visibly open.
  cap('Photo flip-top base',[(R*.93,0),(R,.035*D),(R,.40*D),(R*.94,.44*D),(R*.80,.445*D),(R*.30,.46*D)],m,True)
  cylinder('Visual dispensing collar',(0,0,.49*D),3.4,.12*D,m)
  cylinder('Open flip-top cover',(0, R*.96,.76*D),R*.84,.12*D,m,rot=(math.radians(72),0,0))
  cube('Visible flip hinge',(0,R*.90,.47*D),(D*.28,D*.12,D*.11),m,.9)
  return [],None
 # front-view smooth/ribbed cap on photos 38/39; oblique short beverage caps use profile ratios.
 height_ratio={30:.31,31:.49,32:.54,33:.28,36:.25,37:.25,38:.53,39:.53,41:.54,43:.25,44:.52}.get(rid,.40)
 H=D*height_ratio;ridge=0 if rid==38 else (60 if rid in (31,32,39,41,44) else 36)
 band=rid in (30,33,36,37,43,44)
 outer=[(R*.91,0),(R*.97,H*.05),(R*.97,H*.17)]
 if band:outer += [(R*.92,H*.21),(R,H*.25)]
 outer += [(R,H*.78),(R*.98,H*.94),(R*.92,H)]
 # hollow lower interior but top is closed; thread/liner dimensions are not documented.
 prof=outer+[(R*.78,H),(0,H),(0,H*.88),(R*.80,H*.88),(R*.80,0)]
 cap('Photo closure with '+('ribbed' if ridge else 'smooth')+' grip',prof,m,True,ridges=ridge)
 if rid in (36,37):
  # Visible tether link on product image, not exact hinge performance design.
  cube('Photo tether bridge',(R*.96,0,H*.17),(D*.15,D*.09,H*.17),m,.8)
 if rid in (31,32,41):
  for angle in (0,math.pi):
   pts=[((R*.43)*math.cos(angle-.35),(R*.43)*math.sin(angle-.35),H+.28),((R*.61)*math.cos(angle),(R*.61)*math.sin(angle),H+.28),((R*.43)*math.cos(angle+.35),(R*.43)*math.sin(angle+.35),H+.28)]
   curve('Visual safety arrow embossing',pts,.30,m)
 return [],None
def convert_curves():
 for o in list(bpy.context.scene.objects):
  if o.type=='CURVE':
   bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False)
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def stage(s,name,objs,ref,std,actual):
 pts=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box];mn=Vector([min(v[i] for v in pts) for i in range(3)]);mx=Vector([max(v[i] for v in pts) for i in range(3)]);center=(mn+mx)/2;size=max(mx-mn)
 def light(rel,sz,power):
  bpy.ops.object.light_add(type='AREA',location=center+Vector(rel)*size);o=bpy.context.object;o.data.energy=power*size**2;o.data.shape='DISK';o.data.size=sz*size;o.rotation_euler=(center-o.location).to_track_quat('-Z','Y').to_euler()
 light((1.4,-2.8,2.5),2.0,225);light((-2.0,-1.0,1.1),1.8,120);light((.5,2.2,2.3),1.4,300)
 # Near-front for photo traced cylinders, slightly three-quarter for visibility of physical depth.
 camera_rel=(1.0,-4.5,1.2) if ref['method'] in ('lathe','jar loft','asymmetric loft','silhouette hull') else (2.4,-4.5,2.0)
 bpy.ops.object.camera_add(location=center+Vector(camera_rel)*size);c=bpy.context.object;c.rotation_euler=(center-c.location).to_track_quat('-Z','Y').to_euler();c.data.type='ORTHO';c.data.ortho_scale=size*1.27;c.data.clip_start=.00005;s.camera=c
 s['reference_photo']=ref['photo'];s['reference_product']=ref['url'];s['projected_width_height_ratio']=ref['projectedRatio'];s['body_verification']='Photo traced projection and illustrative depth, NOT manufacturing dimensions';s['method']=ref['method']
 if std:
  s['source_drawing']=std['drawing'];s['verified_reference_mm']=json.dumps({k:round(v,5) for k,v in actual.items()})
 s.render.filepath=str(renders/(name+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 bpy.ops.export_scene.gltf(filepath=str(models/(name+'.glb')),export_format='GLB',use_selection=True,export_extras=True,export_apply=True)
 s.render.filepath='//../renders/'+name+'.png';bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(blends/(name+'.blend')),compress=True)
checks=[]
for job in refdata['jobs']:
 p=job['product'];r=refs[job['reference']];name=job['geometry'];std=standards.get(job.get('standard'))
 if '--one' in sys.argv and p['sku']!='K004_A34_A00_02':continue
 if '--clear' in sys.argv and p['color']!='clear':continue
 if '--refine' in sys.argv and not (p['color']=='clear' or r['method']=='silhouette hull' or p.get('thread')=='42 mm'):continue
 s=clean_scene();s.cycles.samples=14;s.render.resolution_x=560;s.render.resolution_y=560
 c=palette.get(p['color'],palette['white']);trans=1.0 if p['color']=='clear' else .43 if p['color']=='natural' else 0
 m=material('Catalogue colour illustration',c,trans)
 if p['color']=='clear':
  m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.045
  if hasattr(s.cycles,'film_transparent_glass'):s.cycles.film_transparent_glass=True
  if hasattr(s.cycles,'film_transparent_roughness'):s.cycles.film_transparent_roughness=.12
 actual=None
 if r['id'] in (24,25,26):_,actual=canister(p,r,m)
 elif r['id'] in (16,27):_,actual=hull(p,r,m)
 elif r['method'] in ('lathe','jar loft','asymmetric loft'):_,actual=profile_body(p,r,m,std)
 else:_,actual=manual(p,r,m)
 objs=convert_curves()
 if not objs:raise ValueError(name)
 stage(s,name,objs,r,std,actual)
 checks.append(dict(name=name,reference=r['id'],source=r['url'],photo=r['photo'],method=r['method'],projectedRatio=r['projectedRatio'],match=job['match'],standard=std['id'] if std else None,measured_mm={k:round(v,5) for k,v in actual.items()} if actual else None,scope='Photo-derived visual geometry; actual dimensions not verified' ))
 print('MODEL PHOTO',len(checks),name,flush=True)
if '--one' not in sys.argv and '--clear' not in sys.argv and '--refine' not in sys.argv:(blends/'photo-verification.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf-8')
print('DONE',len(checks),flush=True)
