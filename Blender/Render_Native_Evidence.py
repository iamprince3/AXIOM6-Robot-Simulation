import bpy,json,math
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
frames=[json.loads(x) for x in (ROOT/"Verification"/"Native_Pose_Stream.jsonl").read_text().splitlines() if x.strip()]
d=min((x for x in frames if x["gripped"] and x["phase"]==5),key=lambda x:abs(x["joint_deg"][0]),default=next(x for x in frames if x["gripped"]))
joints=[bpy.data.objects[n] for n in ["J1_base_Z","J2_shoulder_Y","J3_elbow_Y","J4_wrist_Z","J5_wrist_Y","J6_tool_X"]]
q=d["joint_deg"]
for o in joints:o.rotation_euler=(0,0,0)
joints[0].rotation_euler.z=math.radians(q[0]);joints[1].rotation_euler.y=-math.radians(q[1]);joints[2].rotation_euler.y=-math.radians(q[2]);joints[3].rotation_euler.z=math.radians(q[3]);joints[4].rotation_euler.y=math.radians(q[4]);joints[5].rotation_euler.x=math.radians(q[5])
bpy.data.objects["Jaw_A"].location.y=.026;bpy.data.objects["Jaw_B"].location.y=-.026
for name,visible in [("Part_held",True),("Part_inbound",False),("Part_outbound",d["cycles"]>0)]:
 o=bpy.data.objects[name];o.hide_viewport=not visible;o.hide_render=not visible
bpy.data.objects["Telemetry status"].data.body="NATIVE PLC CAPTURE | SEQ %d | GRIP ACTIVE"%d["seq"]
bpy.context.view_layer.update()
scene=bpy.context.scene;scene.camera.location=(-4.4,-5.0,3.8);scene.camera.rotation_euler=(Vector((.25,0,.7))-scene.camera.location).to_track_quat("-Z","Y").to_euler();scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='STUDIO';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True
scene.render.resolution_x=1320;scene.render.resolution_y=920;scene.render.resolution_percentage=100
scene.render.filepath=str(ROOT/"Screenshots"/"Blender_Final_Native_Pose_Render.png")
bpy.ops.render.render(write_still=True)
(ROOT/"Verification"/"Rendered_Native_Pose.json").write_text(json.dumps(d,indent=2))

