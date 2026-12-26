# Native CODESYS script executed from an already-open AXIOM6 project.
# All commands target ONLY verified built-in simulation. No hardware action.
from __future__ import print_function
import os,time,uuid,json,traceback
from System.IO import File
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=os.path.join(root,"Verification")
log=open(os.path.join(out,"Media_Demo_Run.log"),"w")
def w(x):log.write(str(x)+"\n");log.flush()
oa=None;session=str(uuid.uuid4());last=-1;frames=[]
try:
 p=projects.primary
 if not p or os.path.normcase(os.path.abspath(p.path))!=os.path.normcase(os.path.join(root,"AXIOM6.project")):raise Exception("Exact AXIOM6 project must be active.")
 a=p.active_application
 devs=[d for d in p.get_children(False) if hasattr(d,"get_simulation_mode")]
 if len(devs)!=1:raise Exception("Expected exactly one simulation capable device")
 if not devs[0].get_simulation_mode():devs[0].set_simulation_mode(True)
 if not devs[0].get_simulation_mode():raise Exception("Simulation not confirmed; abort login")
 w("Confirmed native built-in isolated simulation")
 oa=online.create_online_application(a)
 if not oa.is_logged_in:oa.login(OnlineChangeOption.Never,False)
 if str(oa.application_state).lower()!="run":oa.start()
 w("Native state "+str(oa.application_state))
 if str(oa.application_state).lower()!="run":raise Exception("Not RUN")
 oa.set_prepared_value("GVL_Robot.Start","TRUE");oa.write_prepared_values()
 deadline=time.time()+95
 f=open(os.path.join(out,"Media_Demo_Live_Frames.jsonl"),"w")
 try:
  while time.time()<deadline and not File.Exists(os.path.join(out,"STOP_MEDIA_DEMO.flag")):
   vv=list(oa.read_values(tuple("GVL_Robot."+k for k in ["PacketJoint","PacketPose","PacketStatus"])))
   try:
    g=[]
    for v in vv:
     k=str(v).strip()
     if k.startswith("STRING#"):k=k[7:]
     g.append(k.strip("'").strip('"').split("|"))
    if [len(x) for x in g]!=[7,7,8]:raise ValueError("packet size")
    seqs=[int(float(x[0])) for x in g]
    if not seqs[0]==seqs[1]==seqs[2] or seqs[0]<=last:raise ValueError("packet sequence")
    u,v,z=g;seq=seqs[0]
    d=dict(source="CODESYS_BUILT_IN_SIMULATION",quality="GOOD",session=session,timestamp=time.time(),seq=seq,joint_deg=[float(x) for x in u[1:]],tcp_m=[float(x) for x in v[1:4]],rpy_ypr_deg=[float(x) for x in v[4:7]],speed_deg_s=float(z[1]),state=int(float(z[2])),phase=int(float(z[3])),fault=int(float(z[4])),cycles=int(float(z[5])),gripped=z[6].upper()=="TRUE",active=z[7].upper()=="TRUE")
    tmp=os.path.join(out,"live_pose.tmp");dst=os.path.join(out,"live_pose.json")
    with open(tmp,"w") as h:json.dump(d,h);h.flush()
    if File.Exists(dst):File.Replace(tmp,dst,None)
    else:File.Move(tmp,dst)
    last=seq;frames.append(d);f.write(json.dumps(d)+"\n");f.flush()
   except Exception as e:w("Skipped frame "+str(e))
   system.delay(60)
 finally:f.close()
except:w(traceback.format_exc())
finally:
 if oa:
  try:oa.set_prepared_value("GVL_Robot.Stop","TRUE");oa.write_prepared_values();system.delay(250)
  except Exception:w(traceback.format_exc())
  try:oa.stop();oa.logout();w("Native virtual simulator STOPPED and logged out")
  except Exception:w(traceback.format_exc())
 w("Captured coherent native PLC frames="+str(len(frames)));log.close()
