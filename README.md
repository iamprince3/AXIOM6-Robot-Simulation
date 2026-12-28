# AXIOM6 | Intelligent Six-Axis Virtual Robot Cell

Prince Kumar · Electrical Engineering · Sandip University, Nashik

**Scope:** native CODESYS IEC 61131-3 Structured Text model of a six-revolute-axis articulated robot, with an original Blender geometric digital twin. Academic simulation only. No actual robot, drive, electrical power equipment, force model, physical I/O or certified safety protection.

## Architecture

- F_Atan2: quadrant-safe arctangent for inverse kinematics.
- FB_Forward: six joint coordinates in degrees converted into a world TCP position (metres) and Z-Y-X Euler orientation. Link geometry matches Blender pivot hierarchy.
- FB_Inverse: single positive-elbow analytic inverse with wrist-center decomposition; reachable Cartesian pose -> six bounded joint targets.
- PLC_PRG: cyclic 20 ms native task, deterministic waypoints, synchronized quintic joints, virtual gripper/part state, START/STOP/PAUSE/RESUME/RESET/HOME and faults.
- VISU_Main: native HMI with actual joint positions, rates, TCP, projection points, residuals, state and fault commands. TRACE_ROBOT exists with ten channels; trace UI recording is not asserted unless separately logged.
- GVL_Robot snapshot: nominal 100 ms latch; packed textual groups each carry the same sequence. Native script reads actual simulator variables; local atomic JSON is the read-only transport to Blender.
- Blender: original six-pivot cell with TCP reference, two aligned virtual conveyor stations and gripper model. When telemetry is invalid/stale the scene freezes, with no fake movement.

## Mathematical model

Base shoulder height h=0.42 m. Upper-arm linkage L1=0.62 m. Forearm L2=0.48 m. Tool offset Lt=0.16 m. Joint axes: world Z, local -Y, local -Y, local Z, local +Y, local X.

Let q1..q6 be radians. Wrist position:
rho = L1 cos(q2) + L2 cos(q2+q3)
xw = rho cos(q1), yw = rho sin(q1), zw = h + L1 sin(q2) + L2 sin(q2+q3)

Orientation R = Rz(q1) Ry(-q2-q3) Rz(q4) Ry(q5) Rx(q6).
TCP = pw + R [Lt,0,0]^T.

For inverse kinematics, use wrist centre p - R[ Lt,0,0 ]^T.
c3 = (rho^2 + (zw-h)^2 - L1^2 - L2^2)/(2 L1 L2).
q3 = acos(c3), q1 = atan2(yw,xw),
q2 = atan2(zw-h,rho) - atan2(L2 sin(q3),L1+L2 cos(q3)).
Relative wrist rotation W = (Rz(q1) Ry(-q2-q3))^T R. Recover local Z-Y-X Euler angles for q4..q6. The implementation checks non-finite/domain values, base/arm/wrist singularities and defined joint limits. It implements one permitted branch, not global IK search.

Quintic joint path: s(u)=10u^3 - 15u^4 + 6u^5, q(t)=q0+(qtarget-q0)s(t/T).
T >= max(0.5 s, 1.875 max|delta_q|/60 deg/s, sqrt(5.774 max|delta_q|/120 deg/s²)).
These theoretical joint-segment limits are not physical servo dynamics. Virtual pause/stop freezes immediately and does not claim a certified deceleration profile. Paths are **joint-space**, not geometric Cartesian straight lines.

## How to open and operate (isolated simulation only)

1. Open AXIOM6.project with installed CODESYS V3.5 SP22 Patch 5, Control Win x64 3.5.22.50 device descriptor.
2. Select Online > Simulation, verify checked, then Login and Start. Never select a real device or fieldbus. Initial robot remains stationary.
3. Open VISU_Main under Application. START AUTO repeats 6-point pick/place cycle; STOP holds; PAUSE/RESUME; RESET clears virtual state without automatic restart; HOME moves to park. Presets submit Cartesian poses using native IK. Enter custom commands as GVL_Robot.CommandX/Y/Z/Yaw/Pitch/Roll and pulse MoveCartesian in the watch list.
4. Do not run another CODESYS simulation session concurrently. Close/log out before the separate demonstration.
5. The bundled demo uses native CODESYS scripting for local simulator login/start/read, then Blender read-only receiver. Blender geometry alone is **offline**, not live PLC. See [RESTORE.md](RESTORE.md).

## Fault matrix

| Code | Virtual condition |
|---:|---|
|101|Non-finite or out-of-domain Cartesian input|
|102|Wrist centre too close to base axis|
|103|Unreachable wrist centre|
|104|Straight/folded arm singularity|
|105|Wrist gimbal singularity|
|106|Analytic branch violates configured joint range|
|201|Injected virtual gripper failure|
|202|Injected missing part at pick|

## Evidence

Consult Verification/Native_Functional_Results.json, Native_Runtime.log, Native_Pose_Stream.jsonl, Blender_Final_Geometry_Validation.json and the original initial attempt logs in Checkpoints. Actual observed tests and reference calculations are kept distinct. No third-party CAD or vendor library binaries are distributed. The native project contains application objects and CODESYS environment metadata.

## Limits

Installed SoftMotion component files 4.20.2.0 and tutorial examples were found, but licensed runtime entitlement was not confirmed, so implementation uses independent native ST mathematical simulation; no SoftMotion MC_Group commands, CNC interpreter/G-code, OPC UA, collision physics, real trajectory feedback, external robot controls, WebVisu server or production safety certificate claimed.


## Validation highlights
| Evidence | Recorded result |
|---|---|
| Native build | 0 errors, 0 warnings |
| Native acceptance | 37/37 (36 functional checks plus archive object/restore check) |
| Actual native telemetry | 161 coherent frames in acceptance run |
| Blender geometry checks | 163/163 (161 poses plus 2 station alignments) |
| Maximum sampled joint speed | 59.9638 degrees/s |
| Numerical PLC/Blender position mismatch | 0.000209 mm (geometric consistency only) |
| Additional actual live GUI capture | 186 coherent native PLC frames; 127 fresh Blender screenshots; 32.88 s recorded preview |

The 72-element native HMI is shown both in design mode and live isolated simulation. Native Structured Text, not Ladder Diagram, is used. Initial failed attempts are retained separately.

[21-page technical PDF](Documentation/AXIOM6_Expanded_Technical_Report.pdf) · [Editable Word](Documentation/AXIOM6_Expanded_Technical_Report.docx) · [12-slide PowerPoint](Documentation/AXIOM6_Engineering_Presentation.pptx) · [Actual native PLC / Blender video](Documentation/AXIOM6_Actual_Run_33sec.mp4)

![Actual native running HMI](Screenshots/AXIOM6_NATIVE_HMI_Live.png)

![Actual Blender render of native PLC telemetry](Screenshots/Blender_Final_Native_Pose_Render.png)

The public edition includes exact native .project, native export, authored ST, self-contained Blender model, evidence and scripts. A vendor-inclusive .projectarchive is not redistributed.

## Licensing
MIT applies only to repository-authored source, artwork and documentation. CODESYS and Blender, their APIs and installed dependencies remain under respective vendor licenses.


## Technical report and commissioning SOP (v1.0)

- [15-page technical SOP PDF](Documentation/SOP_v1.0/AXIOM6_Technical_Report_and_SOP_v1.0.pdf)
- [GitHub Markdown SOP and Mermaid sequence](Documentation/SOP_v1.0/AXIOM6_Technical_Report_and_SOP_v1.0.md)

This new report consolidates the existing source, actual screenshots, engineering calculations, restore sequence, alarm handling, and historical 37/37 native acceptance including archive-object check. It does not repeat native runtime execution or claim physical commissioning. The original technical report, editable document, presentations, native artifacts, screenshots, and test evidence are retained unchanged.

## Professional portfolio report and presentation

- **AXIOM6**: [Professional report (9-page PDF)](Documentation/Professional/AXIOM6_Professional_Report.pdf) · [Professional presentation (10-slide PPTX)](Documentation/Professional/AXIOM6_Professional_Presentation.pptx)

The concise professional edition uses original native CODESYS captures, engineering calculations, selected verified logic, historical test results, and documented implementation refinements. The PowerPoint includes standard fade slide transitions. Isolated simulation evidence only; the existing detailed commissioning documentation, screenshots, native sources and tests remain unchanged.


## Reproduction reference index

Native ST and read-only Blender receiver; standalone model is offline.

- Editable scene source: [Blender/AXIOM6_Cell_Final.blend](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/4ccea28e10b23eb959391c1ba00bc592b1206a59/Blender/AXIOM6_Cell_Final.blend)
- Tracked visual or source artifact: [Screenshots/AXIOM6_BLENDER_Live.png](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/4ccea28e10b23eb959391c1ba00bc592b1206a59/Screenshots/AXIOM6_BLENDER_Live.png)
- Tracked visual or source artifact: [Screenshots/AXIOM6_NATIVE_HMI_Design.png](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/4ccea28e10b23eb959391c1ba00bc592b1206a59/Screenshots/AXIOM6_NATIVE_HMI_Design.png)
