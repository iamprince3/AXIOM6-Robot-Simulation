import bpy, math, os, json, time
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def material(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(*color,1);bs.inputs["Metallic"].default_value=metal;bs.inputs["Roughness"].default_value=rough
 return m
orange=material("Robot enamel • amber",(0.94,.29,.035),.3,.27)
steel=material("Machined stainless",(.26,.32,.36),.72,.26)
dark=material("Graphite housing",(.023,.033,.044),.32,.3)
blue=material("Instrument blue",(.025,.22,.33),.35,.31)
floor=material("Factory epoxy",(.11,.15,.18),.13,.42)
white=material("Powder-coated silver",(.65,.72,.76),.55,.29)
gold=material("Safety marking",(.96,.67,.055),.1,.42)
green=material("Virtual status teal",(.03,.75,.38),.3,.3)
def mesh_box(n,loc,scale,mat,parent=None,bev=.015):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=n;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.parent=parent;o.location=loc;o.data.materials.append(mat)
 if bev:
  b=o.modifiers.new("Manufacturing fillets","BEVEL");b.width=bev;b.segments=3; o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 return o
def cyl(n,loc,r,depth,mat,parent=None,axis='Z'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=depth);o=bpy.context.object;o.name=n;o.parent=parent;o.location=loc
 if axis=='X':o.rotation_euler[1]=math.pi/2
 if axis=='Y':o.rotation_euler[0]=math.pi/2
 o.data.materials.append(mat)
 for f in o.data.polygons:f.use_smooth=True
 b=o.modifiers.new("Machined edge","BEVEL");b.width=.008;b.segments=3;o.modifiers.new("Normals","WEIGHTED_NORMAL");return o
def pivot(n,parent,loc):
 o=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(o);o.parent=parent;o.location=loc;o.empty_display_type='ARROWS';o.empty_display_size=.09
 return o
def bolt_ring(parent,center,r,axis):
 for i in range(8):
  a=i*math.pi/4
  if axis=='Y':loc=(center[0]+r*math.cos(a),center[1],center[2]+r*math.sin(a))
  elif axis=='X':loc=(center[0],center[1]+r*math.cos(a),center[2]+r*math.sin(a))
  else:loc=(center[0]+r*math.cos(a),center[1]+r*math.sin(a),center[2])
  cyl("Fastener",loc,.014,.018,white,parent,axis)
mesh_box("Factory floor",(0,0,-.065),(5.3,4.5,.13),floor,bev=.02)
for x in [-1.8,1.8]:
 mesh_box("Safety stripe",(x,0,.008),(.05,3.4,.013),gold,bev=0)
for y in [-1.7,1.7]:
 mesh_box("Safety stripe",(0,y,.008),(3.65,.05,.013),gold,bev=0)
mesh_box("Plinth", (0,0,.065),(.56,.56,.13),dark,bev=.04)
cyl("Stationary pedestal",(0,0,.225),.22,.32,steel);cyl("Base cap",(0,0,.366),.245,.06,dark)
j1=pivot("J1_base_Z",None,(0,0,.42));cyl("Azimuth rotating housing",(0,0,-.035),.195,.10,orange,j1);bolt_ring(j1,(0,0,.019),.16,'Z')
j2=pivot("J2_shoulder_Y",j1,(0,0,0));cyl("Shoulder servo", (0,0,0),.17,.29,orange,j2,'Y');cyl("Shoulder gear cover",(0,.16,0),.124,.025,steel,j2,'Y');bolt_ring(j2,(0,.18,0),.103,'Y')
mesh_box("Upper arm cast frame",(.31,0,0),(.57,.165,.19),orange,j2,bev=.045)
mesh_box("Upper arm service inset",(.31,.09,0),(.39,.028,.105),dark,j2,bev=.02)
j3=pivot("J3_elbow_Y",j2,(.62,0,0));cyl("Elbow joint",(0,0,0),.115,.22,orange,j3,'Y');cyl("Elbow cover",(0,-.12,0),.089,.025,steel,j3,'Y');bolt_ring(j3,(0,-.138,0),.073,'Y')
mesh_box("Forearm cast shell",(.22,0,0),(.43,.125,.14),orange,j3,bev=.035)
mesh_box("Forearm spine",(.22,0,.07),(.32,.083,.025),dark,j3,bev=.008)
j4=pivot("J4_wrist_Z",j3,(.48,0,0));cyl("Wrist joint 4",(0,0,0),.081,.13,dark,j4,'Z')
j5=pivot("J5_wrist_Y",j4,(0,0,0));cyl("Wrist yoke",(0,0,0),.067,.165,orange,j5,'Y')
j6=pivot("J6_tool_X",j5,(0,0,0));cyl("Tool flange",(.05,0,0),.067,.075,steel,j6,'X')
mesh_box("Gripper body",(.092,0,0),(.08,.15,.075),dark,j6,bev=.012)
fingerA=mesh_box("Jaw_A",(.142,.07,0),(.065,.022,.045),steel,j6,bev=.004)
fingerB=mesh_box("Jaw_B",(.142,-.07,0),(.065,.022,.045),steel,j6,bev=.004)
tcp=pivot("TCP_reference",j6,(.16,0,0))
# Factory equipment mockup (not surveyed actual plant)
# Stations align to analytic PLC recipe pick/place TCP (metres), not generic decorative positions.
# The transport frame extends outward in +X; part centre at near edge.
PICK=(.5009594271903046,-.4633151720890005,.8458556623133475)
PLACE=(.5022098247403651,.46079877752396176,.8864965504060813)
for pt,label in [(PICK,"Inbound"),(PLACE,"Outbound")]:
 px,py,pz=pt;x=px+.31;y=py;roller_z=pz-.071
 for dx in [-.25,.25]:
  for dy in [-.19,.19]:
   mesh_box(label+" steel stand",(x+dx,y+dy,roller_z/2),(.065,.065,roller_z),steel,bev=.006)
 mesh_box(label+" conveyor frame",(x,y,roller_z-.075),(.69,.49,.11),dark)
 mesh_box(label+" conveyor bed",(x,y,roller_z-.035),(.67,.44,.04),steel)
 for i in range(9):
  cyl(label+" roller",(x-.28+.07*i,y,roller_z),.025,.43,white,axis='Y')
 for s in [-1,1]:mesh_box(label+" guard",(x,y+s*.23,roller_z+.035),(.73,.022,.065),blue)
part=mesh_box("Part_inbound",PICK,(.075,.075,.085),blue,bev=.007)
outpart=mesh_box("Part_outbound",PLACE,(.075,.075,.085),blue,bev=.007);outpart.hide_viewport=True;outpart.hide_render=True
heldpart=mesh_box("Part_held",(.16,0,0),(.075,.075,.085),blue,j6,bev=.007);heldpart.hide_viewport=True;heldpart.hide_render=True
for x in [-1.7,1.7]:
 for y in [-1.6,1.6]:
  mesh_box("Guard post",(x,y,.58),(.07,.07,1.12),gold)
for y in [-1.6,1.6]:
 mesh_box("Guard rail",(0,y,1.07),(3.4,.045,.04),gold)
# transparent schematic fencing cage deliberately open front and rear for visibility
for x in [-1.7,1.7]:
 mesh_box("Side rail",(x,0,1.07),(.045,3.2,.04),gold)
for y in [-1.55,1.55]:
 for i in range(15):
  x=-1.6+i*.23;mesh_box("Fence vertical",(x,y,.60),(.014,.014,.9),steel,bev=0)
 for z in [.3,.52,.74,.96]:
  mesh_box("Fence horizontal",(0,y,z),(3.25,.014,.014),steel,bev=0)
def text(n,body,loc,size,mat,rot=(0,0,0),parent=None):
 c=bpy.data.curves.new(n,'FONT');c.body=body;c.size=size;c.align_x='CENTER';o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.parent=parent;o.location=loc;o.rotation_euler=rot;o.data.materials.append(mat);return o
mesh_box("Operator console",(-1.25,.65,.39),(.48,.33,.76),blue)
mesh_box("Faceplate",(-1.25,.65,.80),(.47,.34,.06),dark)
for i,m in enumerate([green,gold,orange]):
 cyl("Concept HMI button",(-1.39+i*.14,.65,.848),.045,.036,m)
text("AXIOM6 floor label","AXIOM6 / VIRTUAL ROBOT CELL",(0,-1.94,.012),.14,white)
text("Developer","PRINCE KUMAR  |  SANDIP UNIVERSITY",(0,-2.11,.012),.07,white)
status=text("Telemetry status","PLC LINK: OFFLINE / FROZEN",(0,1.96,.012),.12,gold)
joints=[j1,j2,j3,j4,j5,j6]
def pose(q,grip=False):
 for i,o in enumerate(joints):o.rotation_euler=(0,0,0)
 j1.rotation_euler.z=math.radians(q[0]);j2.rotation_euler.y=-math.radians(q[1]);j3.rotation_euler.y=-math.radians(q[2]);j4.rotation_euler.z=math.radians(q[3]);j5.rotation_euler.y=math.radians(q[4]);j6.rotation_euler.x=math.radians(q[5])
 fingerA.location.y=.026 if grip else .07;fingerB.location.y=-fingerA.location.y
 bpy.context.view_layer.update()
pose([0,20,60,0,-30,0])
def track(obj,target):
 obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(4.15,-5.7,3.45));cam=bpy.context.object;track(cam,(0,0,.58));bpy.context.scene.camera=cam;cam.data.lens=44
for name,loc,power,size in [("Key",(-3,-4,5),1350,5),("Fill",(4,1,3),1050,4),("Rim",(0,4,5),1450,3)]:
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;track(o,(0,0,.65))
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.render.resolution_x=1440;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.world.color=(.18,.18,.18)
scene.render.image_settings.file_format='PNG';scene.render.filepath=str(ROOT/"Screenshots"/"Blender_Aligned_Cell_Render.png")
# Configure human-facing viewport, with model selected but no confusing helper empties.
for o in bpy.context.selected_objects:o.select_set(False)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL'
scene["Scope"]="Original isolated 6R geometric model; dimensions in metres; no real robot safety/drive claims"
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"Blender"/"AXIOM6_Cell_Final.blend"))
# Render separately after project saved.
if os.environ.get("AXIOM_RENDER")=="1":bpy.ops.render.render(write_still=True)

