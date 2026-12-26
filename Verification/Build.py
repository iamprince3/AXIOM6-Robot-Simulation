from __future__ import print_function
import os,traceback
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f=open(os.path.join(root,"Verification","Build.log"),"w")
def w(s):f.write(str(s)+"\n");f.flush()
def load(name,suffix):
 return open(os.path.join(root,"Source",name+"."+suffix+".st")).read()
def child(a,name):
 m=[x for x in a.get_children(name!="PLC_PRG") if x.get_name()==name]
 if len(m)!=1:raise Exception("Expected unique "+name+" got "+str(len(m)))
 return m[0]
p=None
try:
 p=projects.open(os.path.join(root,"AXIOM6.project"))
 a=p.active_application
 w(p.path)
 dev=[x for x in p.get_children(False) if hasattr(x,"get_device_identification")][0]
 if dev.get_device_identification().id!="0000 0004":dev.update(4096,"0000 0004","3.5.22.50");dev.rename("Device");p.save()
 lm=child(a,"Library Manager")
 for lib in lm.get_libraries():
  if "IoStandard" in str(lib) and "3.1.3.1" in str(lib):lm.remove_library(lib)
 g=next((o for o in a.get_children(False) if o.get_name()=="GVL_Robot"),None)
 if g is None:g=a.create_gvl("GVL_Robot")
 g.textual_declaration.replace(load("GVL_Robot","decl"))
 for name,pt in [("F_Atan2",PouType.Function),("FB_Forward",PouType.FunctionBlock),("FB_Inverse",PouType.FunctionBlock)]:
  obj=next((o for o in a.get_children(False) if o.get_name()==name),None)
  if obj is None:
   if pt==PouType.Function:obj=a.create_function(name,"LREAL")
   else:obj=a.create_function_block(name)
  obj.textual_declaration.replace(load(name,"decl"));obj.textual_implementation.replace(load(name,"impl"));w("Created "+name)
 obj=child(a,"PLC_PRG");obj.textual_declaration.replace(load("PLC_PRG","decl"));obj.textual_implementation.replace(load("PLC_PRG","impl"))
 main=child(a,"MainTask");main.interval="20";main.interval_unit="ms"
 for dev in [x for x in p.get_children(False) if hasattr(x,"get_simulation_mode")]:
  dev.set_simulation_mode(True); w("Local virtual target; simulation mode="+str(dev.get_simulation_mode()))
 p.save();w("Core checkpoint saved")
 a.build()
 for cat in system.get_message_categories():
  w("CATEGORY "+str(system.get_message_category_description(cat)))
  for m in system.get_message_objects(cat):w(str(m)+" | "+str(m.object.get_name() if m.object else "")+" | "+str(m.position_text))
 p.save();w("BUILD COMPLETE")
except:w(traceback.format_exc())
finally:
 if p:p.close()
 f.close()



