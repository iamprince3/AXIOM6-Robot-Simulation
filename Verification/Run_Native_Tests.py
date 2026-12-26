# CODESYS native simulator orchestration; every actuator/state and kinematic result is native ST.
from __future__ import print_function
import os,time,json,math,traceback,uuid
from System.IO import File
from System import Array,String
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out=os.path.join(root,"Verification")
log=open(os.path.join(out,"Native_Runtime.log"),"w")
dataf=open(os.path.join(out,"Native_Pose_Stream.jsonl"),"w")
p=None;oa=None;ed=None
session=str(uuid.uuid4()); tests=[]; frames=[]; lastseq=-1
def w(s):log.write(str(s)+"\n");log.flush()
def tag(t):return "GVL_Robot."+t
def num(s):return float(str(s).strip().split("#")[-1])
def boolean(s):return str(s).strip().split("#")[-1].upper()=="TRUE"
def read(t):return oa.read_value(tag(t))
def n(t):return num(read(t))
def b(t):return boolean(read(t))
def write(values):
 for k,v in values.items():oa.set_prepared_value(tag(k),("TRUE" if v else "FALSE") if isinstance(v,bool) else str(v))
 oa.write_prepared_values()
def verify(name,condition,observed,expected):
 d=dict(id="T%02d"%(len(tests)+1),name=name,passed=bool(condition),observed=observed,expected=expected)
 tests.append(d);w(("%s "%("PASS" if condition else "FAIL"))+name+" observed "+str(observed)+" expected "+str(expected))
 return condition
def frame():
 global lastseq
 tags=["PacketJoint","PacketPose","PacketStatus"]
 vv=list(oa.read_values(tuple(tag(x) for x in tags)))
 if len(vv)!=3:return None
 groups=[]
 for v in vv:
  k=str(v).strip()
  if k.startswith("STRING#"):k=k[7:]
  k=k.strip("'").strip('"')
  groups.append(k.split("|"))
 if [len(g) for g in groups]!=[7,7,8]:
  w("Incomplete packet "+str(groups));return None
 seqs=[int(float(g[0])) for g in groups]
 if seqs[0]!=seqs[1] or seqs[1]!=seqs[2]:return None
 seq=seqs[0]
 if seq<=lastseq or seq<5:return None
 a,bb,c=groups
 d=dict(source="CODESYS_BUILT_IN_SIMULATION",quality="GOOD",session=session,timestamp=time.time(),seq=seq,joint_deg=[float(v) for v in a[1:]],tcp_m=[float(v) for v in bb[1:4]],rpy_ypr_deg=[float(v) for v in bb[4:7]],speed_deg_s=float(c[1]),state=int(float(c[2])),phase=int(float(c[3])),fault=int(float(c[4])),cycles=int(float(c[5])),gripped=c[6].upper()=="TRUE",active=c[7].upper()=="TRUE")
 lastseq=seq;frames.append(d);dataf.write(json.dumps(d)+"\n");dataf.flush()
 tmp=os.path.join(out,"live_pose.tmp");dest=os.path.join(out,"live_pose.json")
 with open(tmp,"w") as f:json.dump(d,f);f.flush()
 for j in range(3):
  try:
   if os.path.isfile(dest):File.Replace(tmp,dest,None)
   else:File.Move(tmp,dest)
   break
  except Exception as e:
   if j==2:w("Atomic frame publish failed: "+str(e))
   time.sleep(.015)
 return d
def tick(seconds):
 deadline=time.time()+seconds
 while time.time()<deadline:
  frame(); system.delay(60)
def until(fn,seconds):
 deadline=time.time()+seconds
 while time.time()<deadline:
  frame()
  if fn():return True
  system.delay(60)
 return False
def qs():return [n("Joint[%d]"%i) for i in range(1,7)]
def target_pose(values):
 keys=["CommandX","CommandY","CommandZ","CommandYaw","CommandPitch","CommandRoll"]
 m=dict(zip(keys,values));m["MoveCartesian"]=True;write(m)
def within(q1,q2,tol):return max(abs(x-y) for x,y in zip(q1,q2))<=tol
def cartprime(pose):
 # Test fixture: independent reference transform composed as matrix multiplications.
 def mm(A,B):return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
 def mv(A,v):return [sum(A[i][k]*v[k] for k in range(3)) for i in range(3)]
 def rx(a):return [[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]
 def ry(a):return [[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]
 def rz(a):return [[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]
 a,b,c,d,e,f=map(math.radians,pose);R1=rz(a);R2=mm(R1,ry(-b));R3=mm(R2,ry(-c));R=mm(mm(mm(R3,rz(d)),ry(e)),rx(f))
 x1=mv(R2,[.62,0,0]);x2=mv(R3,[.48,0,0]);x3=mv(R,[.16,0,0]);xyz=[x1[i]+x2[i]+x3[i]+([0,0,.42][i]) for i in range(3)]
 yaw=math.degrees(math.atan2(R[1][0],R[0][0]));pitch=math.degrees(math.asin(max(-1,min(1,-R[2][0]))));roll=math.degrees(math.atan2(R[2][1],R[2][2]))
 return xyz+[yaw,pitch,roll]
try:
 p=projects.open(os.path.join(root,"AXIOM6.project"));app=p.active_application
 dev=[x for x in p.get_children(False) if hasattr(x,"get_simulation_mode")][0]
 dev.set_simulation_mode(True)
 if not dev.get_simulation_mode():raise Exception("Simulation mode not confirmed; abort")
 verify("Built-in isolated virtual target",dev.get_simulation_mode(),str(dev.get_simulation_mode()),True)
 oa=online.create_online_application(app);oa.login(OnlineChangeOption.Never,False);oa.start()
 time.sleep(.4);w("Native state "+str(oa.application_state))
 try:
  vis=next(o for o in app.get_children(False) if o.get_name()=="VISU_Main");vis.open_editor();w("Native VISU_Main editor opened")
 except Exception as e:w("Native GUI open limitation "+str(e))
 tick(3.0)
 verify("Native stopped default",n("State")==0 and not b("Active"),[n("State"),b("Active")],[0,False])
 home=[0,20,60,0,-30,0]
 verify("Initial six joints",within(qs(),home,.001),qs(),home)
 ref=cartprime(home)
 actual=[n("TCPX"),n("TCPY"),n("TCPZ")]
 verify("Independent initial FK position",within(actual,ref[:3],.0005),actual,ref[:3])
 verify("Heartbeat frame stream updates",len(frames)>2,len(frames),">2")
 # 5 full six-axis analytic round-trip tests and five commanded Cartesian endpoint tests.
 poses=[[20,15,55,10,-25,40],[-35,5,75,-20,-45,-30],[55,32,48,27,-20,35],[-70,-12,85,50,-35,-50],[10,45,35,-35,-55,75]]
 for idx,q in enumerate(poses):
  values={"TestQ[%d]"%(i+1):v for i,v in enumerate(q)};values["TestExecute"]=True
  write(values);tick(.18);obs=[b("TestValid"),n("TestPosError"),n("TestRotError"),n("TestFault")]
  verify("6R FK-IK roundtrip pose %d"%(idx+1),obs[0] and obs[1]<=.0005 and obs[2]<=.05 and obs[3]==0,obs,[True,"<=0.0005 m","<=0.05 deg",0])
  expected=cartprime(q);target_pose(expected);tick(.15)
  done=until(lambda: not b("Active"),12)
  actual=[n("TCPX"),n("TCPY"),n("TCPZ")]
  verify("Cartesian command %d endpoint and branch"%(idx+1),done and n("Fault")==0 and within(actual,expected[:3],.0005) and within(qs(),q,.06),dict(q=qs(),tcp=actual,fault=n("Fault")),dict(q=q,tcp=expected[:3]))
 # Exact UI Cartesian command presets (test PLC command payloads; GUI click itself is separate).
 for idx,expected in enumerate([[.8,.1,.85,30,-15,10],[.6,-.25,.74,-25,-30,-20]]):
  target_pose(expected);tick(.15)
  done=until(lambda:not b("Active"),15)
  actual=[n("TCPX"),n("TCPY"),n("TCPZ")]
  verify("Native HMI preset command %d payload"%(idx+1),done and n("Fault")==0 and within(actual,expected[:3],.0005),[n("Fault"),actual],[0,expected[:3]])
 # rate observed across all sampled segments
 verify("Quintic maximum native sampled axis rate",max(d["speed_deg_s"] for d in frames)<=60.1,max(d["speed_deg_s"] for d in frames),"<=60.1 deg/s")
 # invalid targets and fault latch
 before=qs();target_pose([1.95,1.95,1.95,0,0,0]);tick(.25)
 verify("Out-of-workspace target rejected",int(n("Fault"))==103 and not b("Active") and within(qs(),before,.001),[n("Fault"),qs()],[103,before])
 write({"Start":True});tick(.2);verify("Fault latch blocks start",n("Fault")==103 and not b("Active"),[n("Fault"),b("Active")],[103,False])
 write({"Reset":True});tick(.2);verify("Reset clears fault, no restart",n("Fault")==0 and not b("Active"),[n("Fault"),b("Active")],[0,False])
 target_pose([2.5,0,0.5,0,0,0]);tick(.2);verify("Out-of-domain command rejected",n("Fault")==101,n("Fault"),101)
 write({"Reset":True});tick(.18)
 target_pose([.16,0,.42,0,0,0]);tick(.2);verify("Base-axis singular target rejected",n("Fault")==102,n("Fault"),102)
 write({"Reset":True});tick(.18)
 target_pose([1.26,0,.42,0,0,0]);tick(.2)
 verify("Straight-arm singular target rejected",n("Fault")==104,n("Fault"),104)
 write({"Reset":True});tick(.18)
 # pause and resume
 write({"Home":True});tick(.4)
 write({"Pause":True});tick(.18);hold=qs();tick(.5)
 verify("Pause freezes all six joints",b("Paused") and n("State")==30 and within(qs(),hold,.001),[b("Paused"),n("State"),qs()],[True,30,hold])
 write({"Resume":True});tick(.3)
 verify("Resume yields actual new pose",not b("Paused") and not within(qs(),hold,.01),[b("Paused"),qs()],[False,"position changes"])
 done=until(lambda:not b("Active"),10);verify("Home endpoint",done and within(qs(),home,.001),qs(),home)
 # automatic cycle and stop
 initial=n("Cycles");write({"Start":True});tick(.4)
 verify("Automatic start and motion",b("Active") and n("Phase")>=2,[b("Active"),n("Phase")],[True,">=2"])
 gripped=until(lambda:b("Gripped"),10);verify("Simulated pick confirms gripper",gripped,b("Gripped"),True)
 complete=until(lambda:n("Cycles")>initial,15)
 verify("Pick-place cycle counter",complete and n("Cycles")==initial+1 and not b("Gripped"),[n("Cycles"),b("Gripped")],[initial+1,False])
 write({"Stop":True});tick(.2);hold=qs();tick(.35)
 verify("STOP holds robot",not b("Active") and n("State")==0 and within(qs(),hold,.001),[b("Active"),n("State"),qs()],[False,0,hold])
 # gripper fault and missing part
 write({"SimGripperFault":True,"Start":True});tick(.3)
 verify("Injected gripper failure latches",n("Fault")==201 and not b("Active"),[n("Fault"),b("Active")],[201,False])
 write({"SimGripperFault":False,"Reset":True});tick(.25)
 write({"SimPartMissing":True,"Start":True})
 missing=until(lambda:n("Fault")!=0,12)
 verify("Missing virtual part prevents grip",missing and n("Fault")==202 and not b("Gripped"),[n("Fault"),b("Gripped")],[202,False])
 write({"SimPartMissing":False,"Reset":True});tick(.25)
 verify("Safe final state",not b("Active") and n("Fault")==0 and not b("Gripped"),[b("Active"),n("Fault"),b("Gripped")],[False,0,False])
 verify("Coherent telemetry sequence",all(frames[i]["seq"]>frames[i-1]["seq"] for i in range(1,len(frames))),len(frames),"strictly increasing")
 verify("Finite actual PLC positions",all(not math.isnan(v) and not math.isinf(v) for d in frames for v in d["tcp_m"]+d["joint_deg"]),len(frames),"all finite")
except:w(traceback.format_exc())
finally:
 if oa:
  try:write({"Stop":True,"Start":False,"Home":False,"MoveCartesian":False});time.sleep(.25)
  except Exception:w(traceback.format_exc())
  try:oa.stop();w("Native simulator STOPPED")
  except Exception:w(traceback.format_exc())
  try:oa.logout();w("Native simulator logged out")
  except Exception:w(traceback.format_exc())
 if p:
  try:
   p.export_xml([o for o in p.active_application.get_children(False) if o.get_name() in ["GVL_Robot","PLC_PRG","F_Atan2","FB_Forward","FB_Inverse"]],path=os.path.join(root,"Source","AXIOM6_Actual_PLCopen.xml"),recursive=False,declarations_as_plaintext=True)
  except Exception:w(traceback.format_exc())
  try:
   arch=os.path.join(root,"AXIOM6.projectarchive")
   if os.path.exists(arch):raise Exception("Existing archive not overwritten")
   try:p.save_archive(arch,"AXIOM6 isolated native ST simulation",ArchiveCategories.none)
   except TypeError:p.save_archive(arch,"AXIOM6 isolated native ST simulation",Array[String]([]),ArchiveCategories.none)
   w("Native projectarchive saved "+str(os.path.getsize(arch)))
  except Exception:w(traceback.format_exc())
  try:p.close()
  except Exception:w(traceback.format_exc())
  try:
   dest=os.path.join(root,"Checkpoints","Archive_Restore")
   os.makedirs(dest)
   rp=projects.open_archive(arch,os.path.join(dest,"AXIOM6_Restore.project"),False,categories_to_extract=ArchiveCategories.none)
   names=[o.get_name() for o in rp.active_application.get_children(True)]
   required=["GVL_Robot","PLC_PRG","F_Atan2","FB_Forward","FB_Inverse","VISU_Main","TRACE_ROBOT"]
   verify("Native archive restore object check",all(n in names for n in required),names,required)
   rp.active_application.build()
   for cat in system.get_message_categories():
    if "Build" in str(system.get_message_category_description(cat)):
     for m in system.get_message_objects(cat):w("RESTORE BUILD: "+str(m))
   rp.close()
  except Exception:w(traceback.format_exc())
 with open(os.path.join(out,"Native_Functional_Results.json"),"w") as f:json.dump(dict(total=len(tests),passed=sum(1 for r in tests if r["passed"]),failed=sum(1 for r in tests if not r["passed"]),frames=len(frames),session=session,tests=tests),f,indent=2)
 dataf.close();log.close()



