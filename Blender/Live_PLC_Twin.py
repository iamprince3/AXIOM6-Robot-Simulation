"""Read-only Blender visualization of coherent native CODESYS simulation snapshots.
No PLC commands or process model; Blender applies measured simulated joints only."""
import bpy, json, math, time
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
SNAP=ROOT/"Verification"/"live_pose.json"
names=["J1_base_Z","J2_shoulder_Y","J3_elbow_Y","J4_wrist_Z","J5_wrist_Y","J6_tool_X"]
joints=[bpy.data.objects[n] for n in names]
tcp=bpy.data.objects["TCP_reference"]
status=bpy.data.objects["Telemetry status"]
jawA,jawB=bpy.data.objects["Jaw_A"],bpy.data.objects["Jaw_B"]
last=None
last_pose=None
last_good_time=0
accepted=0
def apply(d):
 global last,last_pose,last_good_time,accepted
 seq=int(d["seq"]); q=list(map(float,d["joint_deg"]));xyz=list(map(float,d["tcp_m"]))
 if d["source"]!="CODESYS_BUILT_IN_SIMULATION" or d.get("quality")!="GOOD":raise ValueError("source/quality")
 if len(q)!=6 or len(xyz)!=3 or not all(math.isfinite(x) for x in q+xyz):raise ValueError("finite array")
 if not all(lo<=x<=hi for x,lo,hi in zip(q,[-171,-96,1,-181,-86,-181],[171,101,156,181,86,181])):raise ValueError("joint bounds")
 if not -0.5<=time.time()-d["timestamp"]<=1.5:raise ValueError("stale")
 key=(d["session"],seq)
 if last and key[0]==last[0] and seq<=last[1]:return False
 for o in joints:o.rotation_euler=(0,0,0)
 joints[0].rotation_euler.z=math.radians(q[0]);joints[1].rotation_euler.y=-math.radians(q[1]);joints[2].rotation_euler.y=-math.radians(q[2]);joints[3].rotation_euler.z=math.radians(q[3]);joints[4].rotation_euler.y=math.radians(q[4]);joints[5].rotation_euler.x=math.radians(q[5])
 jawA.location.y=.026 if d["gripped"] else .07;jawB.location.y=-jawA.location.y
 for nm,visible in [("Part_held",d["gripped"]),("Part_inbound",not d["gripped"]),("Part_outbound",d["cycles"]>0)]:
  o=bpy.data.objects.get(nm)
  if o is not None:o.hide_viewport=not visible;o.hide_render=not visible
 bpy.context.view_layer.update()
 actual=list(tcp.matrix_world.translation);err=math.dist(actual,xyz)
 if err>.0005:raise ValueError("PLC/Blender TCP mismatch %.6fm"%err)
 last=key;last_pose=q;last_good_time=time.time();accepted+=1
 status.data.body="LIVE PLC | STATE %d | CYCLES %d | TCP %.2f mm"%(d["state"],d["cycles"],err*1000)
 with open(ROOT/"Verification"/("Blender_Headless_Observations.jsonl" if bpy.app.background else "Blender_Live_Observations.jsonl"),"a",encoding="utf-8") as f:f.write(json.dumps({"time":time.time(),"session":key[0],"seq":seq,"joint_deg":q,"plc_tcp_m":xyz,"blender_tcp_m":actual,"error_m":err,"state":d["state"],"cycles":d["cycles"]})+"\n")
 return True
def poll():
 try:
  d=json.loads(SNAP.read_text(encoding="utf-8"))
  apply(d)
 except (OSError,ValueError,KeyError,TypeError):
  pass
 if time.time()-last_good_time>1.5:
  status.data.body="PLC LINK: OFFLINE / STALE - FROZEN"
  bpy.context.scene["PLC_LINK_STATUS"]="STALE"
 else:bpy.context.scene["PLC_LINK_STATUS"]="LIVE"
 return .12
if bpy.app.background:
 start=time.time();deadline=start+180; seen_stale=False; frozen_pose=None; freeze_unchanged=False
 while time.time()<deadline:
  poll()
  if accepted>5 and time.time()-last_good_time>1.6:
   seen_stale=True; frozen_pose=[list(o.rotation_euler) for o in joints]; time.sleep(0.35); poll(); freeze_unchanged=frozen_pose==[list(o.rotation_euler) for o in joints];break
  time.sleep(.12)
 (ROOT/"Verification"/"Blender_Live_Consumer_Result.json").write_text(json.dumps({"accepted":accepted,"stale_detected":seen_stale,"freeze_unchanged":freeze_unchanged,"last_pose":last_pose},indent=2))
else:
 bpy.app.timers.register(poll,persistent=True)



