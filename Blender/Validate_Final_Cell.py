"""Independent Blender transform validation of archived real native PLC frames.
This is offline replay for numerical cross-validation, not a live connection claim."""
import bpy, json, math
from mathutils import Matrix, Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
f=ROOT/"Verification"/"Native_Pose_Stream.jsonl"
if not f.is_file() or not f.stat().st_size:f=ROOT/"Checkpoints"/"Unpacked_Native_Pose_Stream.jsonl"
frames=[json.loads(line) for line in f.read_text().splitlines() if line.strip()]
joints=[bpy.data.objects[n] for n in ["J1_base_Z","J2_shoulder_Y","J3_elbow_Y","J4_wrist_Z","J5_wrist_Y","J6_tool_X"]]
tcp=bpy.data.objects["TCP_reference"]
def pose(q):
 for o in joints:o.rotation_euler=(0,0,0)
 joints[0].rotation_euler.z=math.radians(q[0]);joints[1].rotation_euler.y=-math.radians(q[1]);joints[2].rotation_euler.y=-math.radians(q[2]);joints[3].rotation_euler.z=math.radians(q[3]);joints[4].rotation_euler.y=math.radians(q[4]);joints[5].rotation_euler.x=math.radians(q[5]);bpy.context.view_layer.update()
rows=[]
for d in frames:
 if d.get("source")!="CODESYS_BUILT_IN_SIMULATION" or d.get("quality")!="GOOD":continue
 pose(d["joint_deg"])
 actual=list(tcp.matrix_world.translation);err=math.dist(actual,d["tcp_m"])
 a,b,c=map(math.radians,d["rpy_ypr_deg"]);expect=Matrix.Rotation(a,3,"Z")@Matrix.Rotation(b,3,"Y")@Matrix.Rotation(c,3,"X")
 # angular residual from trace of relative rotation; Blender float precision acknowledged.
 diff=expect.transposed()@tcp.matrix_world.to_3x3()
 cosv=max(-1,min(1,(diff[0][0]+diff[1][1]+diff[2][2]-1)/2))
 errDeg=math.degrees(math.acos(cosv))
 rows.append({"seq":d["seq"],"position_error_m":err,"orientation_error_deg":errDeg,"pass":err<=.0005 and errDeg<=.1})
# Compare station target geometry to exact independent native recipe FK via Blender transform.
for q,n in [([-45,-15,85,15,-50,5],"Part_inbound"),([45,-12,84,-15,-45,-5],"Part_outbound")]:
 obj=bpy.data.objects[n];obj.hide_viewport=False;pose(q); actual=list(tcp.matrix_world.translation);target=list(obj.matrix_world.translation);err=math.dist(actual,target)
 rows.append({"station":n,"position_error_m":err,"pass":err<=.0005})
result={"source_file":str(f.name),"total":len(rows),"passes":sum(r["pass"] for r in rows),"fails":sum(not r["pass"] for r in rows),"max_position_error_m":max(r["position_error_m"] for r in rows),"max_orientation_error_deg":max(r.get("orientation_error_deg",0) for r in rows),"rows":rows}
(ROOT/"Verification"/"Blender_Final_Geometry_Validation.json").write_text(json.dumps(result,indent=2))
print(result["total"],result["passes"],result["fails"],result["max_position_error_m"],result["max_orientation_error_deg"])

