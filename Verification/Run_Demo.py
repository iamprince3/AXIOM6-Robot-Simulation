# Run from CODESYS scripting; separate isolated software demo only.
from __future__ import print_function
import os,time,json,uuid,traceback
from System.IO import File
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=os.path.join(root,"Verification")
log=open(os.path.join(out,"Demo_Run.log"),"w")
def w(s):log.write(str(s)+"\n");log.flush()
p=None;oa=None
session=str(uuid.uuid4());last=-1
try:
 if os.path.exists(os.path.join(out,"STOP_DEMO.flag")):raise Exception("STOP_DEMO.flag already exists; remove only after checking previous demo stopped.")
 p=projects.open(os.path.join(root,"AXIOM6.project"))
 a=p.active_application
 devs=[d for d in p.get_children(False) if hasattr(d,"get_simulation_mode")]
 if len(devs)!=1:raise Exception("Expected one isolated virtual target")
 dev=devs[0];dev.set_simulation_mode(True)
 if not dev.get_simulation_mode():raise Exception("Simulation mode could not be verified. No login.")
 oa=online.create_online_application(a);oa.login(OnlineChangeOption.Never,False);oa.start()
 w("Verified isolated native simulator state "+str(oa.application_state))
 if str(oa.application_state).lower()!="run":raise Exception("Native PLC not RUN")
 oa.set_prepared_value("GVL_Robot.Start","TRUE");oa.write_prepared_values()
 deadline=time.time()+180
 while time.time()<deadline and not os.path.exists(os.path.join(out,"STOP_DEMO.flag")):
  vals=list(oa.read_values(tuple("GVL_Robot."+k for k in ["PacketJoint","PacketPose","PacketStatus"])))
  try:
   g=[]
   for v in vals:
    k=str(v).strip()
    if k.startswith("STRING#"):k=k[7:]
    g.append(k.strip("'").strip('"').split("|"))
   if [len(x) for x in g]!=[7,7,8]:raise ValueError("size")
   seqs=[int(float(x[0])) for x in g]
   if not seqs[0]==seqs[1]==seqs[2] or seqs[0]<=last:raise ValueError("seq")
   u,v,z=g;seq=seqs[0]
   d=dict(source="CODESYS_BUILT_IN_SIMULATION",quality="GOOD",session=session,timestamp=time.time(),seq=seq,joint_deg=[float(x) for x in u[1:]],tcp_m=[float(x) for x in v[1:4]],rpy_ypr_deg=[float(x) for x in v[4:7]],speed_deg_s=float(z[1]),state=int(float(z[2])),phase=int(float(z[3])),fault=int(float(z[4])),cycles=int(float(z[5])),gripped=z[6].upper()=="TRUE",active=z[7].upper()=="TRUE")
   tmp=os.path.join(out,"live_pose.tmp");dst=os.path.join(out,"live_pose.json")
   with open(tmp,"w") as f:json.dump(d,f);f.flush()
   if File.Exists(dst):File.Replace(tmp,dst,None)
   else:File.Move(tmp,dst)
   last=seq
  except Exception as e:w("Frame skipped: "+str(e))
  system.delay(60)
except:w(traceback.format_exc())
finally:
 if oa:
  try:oa.set_prepared_value("GVL_Robot.Stop","TRUE");oa.write_prepared_values();system.delay(200)
  except Exception:w(traceback.format_exc())
  try:oa.stop();oa.logout();w("Native virtual simulator stopped and logged out")
  except Exception:w(traceback.format_exc())
 if p:p.close()
 log.close()
