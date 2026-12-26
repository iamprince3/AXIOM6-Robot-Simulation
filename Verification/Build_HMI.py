from __future__ import print_function
import os,traceback
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f=open(os.path.join(root,"Verification","HMI_Build.log"),"w")
def w(s):f.write(str(s)+"\n");f.flush()
def child(a,n):return next((x for x in a.get_children(False) if x.get_name()==n),None)
def optional(e,k,v):
 try:e.set_property(k,v)
 except Exception as ex:w("Optional style property "+k+" "+str(ex))
def rect(x,y,ww,hh,txt="",tag=None,color="16#FFF3F6F9",typ=None,action=None):
 e=el.add_element(typ or VisualElementType.Rectangle)
 for k,v in [('Position.X',x),('Position.Y',y),('Position.Width',ww),('Position.Height',hh),('Texts.Text',txt)]:e.set_property(k,v)
 optional(e,"Color variables.Normal state.Filling color",color)
 if tag:e.set_property("Text variables.Text variable","GVL_Robot."+tag)
 if action:e.add_input_action(vis.input_action_factory.create_execute_st_code(action),InputActionEventType.OnMouseClick)
 return e
def button(x,y,wid,txt,action,color):
 return rect(x,y,wid,48,txt,color=color,typ=VisualElementType.Button,action=action)
def dot(x,y,tagx,tagy,c):
 e=rect(x,y,16,16,color=c,typ=VisualElementType.Ellipse)
 e.set_property("Absolute movement.Movement.X","LREAL_TO_DINT(GVL_Robot."+tagx+" * 116.0)")
 e.set_property("Absolute movement.Movement.Y","LREAL_TO_DINT(-GVL_Robot."+tagy+" * 116.0)")
 return e
p=None
try:
 p=projects.open(os.path.join(root,"AXIOM6.project"));a=p.active_application
 for name in ["GVL_Robot","PLC_PRG"]:
  o=child(a,name);o.textual_declaration.replace(open(os.path.join(root,"Source",name+".decl.st")).read())
  if name=="PLC_PRG":o.textual_implementation.replace(open(os.path.join(root,"Source",name+".impl.st")).read())
 p.save()
 vis=child(a,"VISU_Main")
 if vis is None:vis=a.create_visualobject("VISU_Main")
 vis.begin_modify()
 try:
  el=vis.visual_element_list
  for i in range(len(el)-1,-1,-1):el.remove_at(i)
  rect(12,8,1255,42,"AXIOM6 | INTELLIGENT SIX-AXIS VIRTUAL ROBOT CELL",color="16#FFD4E8F2")
  for i,(title,tag) in enumerate([("STATE %d","State"),("WAYPOINT %d","Phase"),("PRODUCTS %d","Cycles"),("FAULT CODE %d","Fault"),("FRAME %d","SnapEnd")]):
   rect(12+251*i,58,243,34,title,tag)
  rect(12,104,640,28,"ACTUAL PLC POSITION | XY top view and XZ elevation",color="16#FFD4E8F2")
  rect(12,138,310,360,"",color="16#FFE5EDF2");rect(334,138,318,360,"",color="16#FFE5EDF2")
  # Schematic point views; positions are real native FK outputs, with explicit scale.
  rect(17,142,300,24,"XY: 116 pixels per metre")
  rect(339,142,308,24,"XZ: 116 pixels per metre")
  rect(20,321,295,2,color="16#FF9EACB4");rect(166,172,2,310,color="16#FF9EACB4")
  rect(344,466,297,2,color="16#FF9EACB4");rect(489,172,2,296,color="16#FF9EACB4")
  dot(158,313,"ElbowX","ElbowY","16#FFF6BA55")
  dot(158,313,"WristX","WristY","16#FF48769C")
  dot(158,313,"TCPX","TCPY","16#FF31A36A")
  dot(481,458,"ElbowX","ElbowZ","16#FFF6BA55")
  dot(481,458,"WristX","WristZ","16#FF48769C")
  dot(481,458,"TCPX","TCPZ","16#FF31A36A")
  rect(12,503,208,30,"ELBOW",color="16#FFFFD58F");rect(228,503,208,30,"WRIST",color="16#FFB9D6EE");rect(444,503,208,30,"TCP",color="16#FFB0E3CA")
  rect(670,104,597,28,"SERVO MODEL | JOINT ANGLE / TARGET / RATE",color="16#FFD4E8F2")
  for i in range(6):
   y=141+i*48
   rect(670,y,75,42,"J"+str(i+1),color="16#FFDCEAF1")
   rect(752,y,165,42,"%.2f deg","Joint["+str(i+1)+"]")
   rect(924,y,165,42,"%.2f deg","Target["+str(i+1)+"]")
   rect(1096,y,171,42,"%.2f deg/s","Velocity["+str(i+1)+"]")
  rect(670,436,294,40,"Position residual %.4f m","PositionError")
  rect(972,436,295,40,"Rotation residual %.3f deg","OrientationError")
  rect(670,483,294,50,"Max speed %.2f deg/s","MaxSpeed")
  rect(972,483,295,50,"Gripper closed %s","Gripped")
  for i,(label,tag,co) in enumerate([("TCP X %.3f m","TCPX","16#FFF3F6F9"),("TCP Y %.3f m","TCPY","16#FFF3F6F9"),("TCP Z %.3f m","TCPZ","16#FFF3F6F9"),("Yaw %.2f deg","Yaw","16#FFF3F6F9"),("Pitch %.2f deg","Pitch","16#FFF3F6F9"),("Roll %.2f deg","Roll","16#FFF3F6F9")]):
   rect(12+i*209,541,201,35,label,tag,co)
  for i,(label,tag,co) in enumerate([("START AUTO","Start","16#FFB1E3C6"),("STOP","Stop","16#FFF2B3AD"),("PAUSE","Pause","16#FFFFDB95"),("RESUME","Resume","16#FFB1E3C6"),("RESET","Reset","16#FFD9E7F0"),("HOME","Home","16#FFD9E7F0")]):
   button(12+i*209,585,201,label,"GVL_Robot."+tag+" := TRUE;",co)
  button(12,642,301,"CARTESIAN TARGET A","GVL_Robot.CommandX:=0.80; GVL_Robot.CommandY:=0.10; GVL_Robot.CommandZ:=0.85; GVL_Robot.CommandYaw:=30.0; GVL_Robot.CommandPitch:=-15.0; GVL_Robot.CommandRoll:=10.0; GVL_Robot.MoveCartesian:=TRUE;","16#FFD9E7F0")
  button(322,642,302,"CARTESIAN TARGET B","GVL_Robot.CommandX:=0.60; GVL_Robot.CommandY:=-0.25; GVL_Robot.CommandZ:=0.74; GVL_Robot.CommandYaw:=-25.0; GVL_Robot.CommandPitch:=-30.0; GVL_Robot.CommandRoll:=-20.0; GVL_Robot.MoveCartesian:=TRUE;","16#FFD9E7F0")
  button(633,642,302,"TOGGLE PART MISSING","GVL_Robot.SimPartMissing:=NOT GVL_Robot.SimPartMissing;","16#FFFFDB95")
  button(944,642,323,"TOGGLE GRIPPER FAULT","GVL_Robot.SimGripperFault:=NOT GVL_Robot.SimGripperFault;","16#FFF2B3AD")
  rect(12,697,625,32,"Part missing simulated: %s","SimPartMissing")
  rect(646,697,621,32,"Gripper fault simulated: %s","SimGripperFault")
  rect(12,735,1255,30,"Academic simulation only | No physical motion, no certified safety | Native ST + actual PLC variables")
  w("VISU_Main elements "+str(len(el)))
 finally:vis.end_modify()
 p.save()
 try:
  tr=next((o for o in a.get_children(True) if o.get_name()=="TRACE_ROBOT"),None)
  if tr is not None:raise Exception("Existing trace preserved")
  tr=trace.create(a,"TRACE_ROBOT","MainTask")
  for tag,color in [("Joint[1]",0xFF186FA7),("Joint[2]",0xFF007B53),("Joint[3]",0xFFA46E16),("Joint[4]",0xFF8328B8),("Joint[5]",0xFF295086),("Joint[6]",0xFF22A364),("TCPX",0xFF165A91),("TCPY",0xFFAA5A27),("TCPZ",0xFF555555),("MaxSpeed",0xFF008888)]:
   tv=tr.add_trace_variable(variableName="GVL_Robot."+tag,graphColor=color)
   di=tr.diagrams.add();di.add_diagram_variable(tv);di.name=tag.replace("[","_").replace("]","")
  tr.every_n_cycles=1
  tr.export_native(os.path.join(root,"Verification","Native_Trace.export"),recursive=True)
  w("Native trace created")
 except Exception as e:w("Trace limitation: "+str(e))
 p.save()
 p.export_native([vis],os.path.join(root,"Verification","Native_VISU_Main.export"),recursive=False)
 a.build()
 for cat in system.get_message_categories():
  w("CATEGORY "+str(system.get_message_category_description(cat)))
  for m in system.get_message_objects(cat):w(str(m)+" | "+str(m.object.get_name() if m.object else "")+" | "+str(m.position_text))
 p.save();w("HMI BUILD COMPLETE")
except:w(traceback.format_exc())
finally:
 if p:p.close()
 f.close()

