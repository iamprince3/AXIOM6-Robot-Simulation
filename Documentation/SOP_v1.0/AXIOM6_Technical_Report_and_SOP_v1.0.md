Native CODESYS structured-text control and Blender geometric digital twin

# AXIOM6 | Intelligent Six-Axis Virtual Robot Cell
## Technical Report and Standard Operating Procedure
Native CODESYS structured-text control and Blender geometric digital twin
| Project metadata | Detail |
| --- | --- |
| Author / role | Prince Kumar, B.Tech Electrical Engineering |
| Institution | Sandip University, Nashik |
| Document | v1.0 \| 27 December 2026 |
| Software | CODESYS V3.5 SP22 Patch 5 |
| Target | Control Win V3 x64 3.5.22.50 virtual descriptor |
| Task | 20 ms cyclic MainTask |
| GitHub | https://github.com/iamprince3/AXIOM6-Robot-Simulation |
| LinkedIn | Profile: linkedin.com/in/prince-kumar782/; project entry link: [pending] |

<div style="background:#FEF2F2;border-left:4px solid #D32F2F;padding:10px">SCOPE: Software-only isolated simulation. No physical PLC, plant, certified safety or industrial deployment. Original native evidence is quoted; this document build does not rerun CODESYS.</div>

Source snapshot commit: aab508917f8448626e6e1fd3789c5d75fc8e7fd9


## 2. Executive summary

### Problem statement

A six-axis cell requires deterministic pose generation, bounded joint motion and coherent visualization without relying on a physical robot or motion runtime entitlement.

### Engineering solution

Native IEC 61131-3 ST computes single-branch analytical inverse kinematics, forward kinematics, quintic joint trajectories and a repeated virtual pick-and-place sequence. A read-only local JSON bridge supplies actual simulator angles to the Blender pivot hierarchy.

### Recorded outcomes

| Evidence | Recorded result |
| --- | --- |
| Compilation | 0 errors, 0 warnings; original native build |
| Native acceptance | 37/37, including 1 archive object check |
| PLC/Blender geometry | 163/163 (161 poses, 2 station alignments) |
| Max sampled joint speed | 59.9638 deg/s |
| Geometric position discrepancy | 0.000209 mm; not physical accuracy |
| Live media | 186 native frames; 127 Blender screenshots; 32.88 sec preview |

<div style="background:#F0FDF4;border-left:4px solid #2E7D32;padding:10px">Verified historical evidence: acceptance records and genuine repository screenshots. No claim of independent new native runtime execution.</div>

Evidence and source: https://github.com/iamprince3/AXIOM6-Robot-Simulation


## 3. Software & PC environment prerequisites

| Requirement | Version / setting | Commissioning note |
| --- | --- | --- |
| CODESYS | V3.5 SP22 Patch 5 | Official IDE only |
| Virtual device | Control Win V3 x64 3.5.22.50 | Built-in Simulation; no physical target |
| Blender | 5.3.1 | Optional viewer; offline model not live data |
| Libraries | Installed IEC standard components | No vendor binaries bundled; SoftMotion entitlement unconfirmed |
| PG/PC networking | No physical IP / fieldbus | No GSD/EDS or PROFINET required |

### Restore boundary

Exact verified native AXIOM6.project is public; source export and separate Blender model included. Fresh-clone hash verification is not fresh native compilation.

<div style="background:#EFF6FF;border-left:4px solid #1D4ED8;padding:10px">Keep the original native files, exported source and logs immutable. Work only in a disposable clone or separate project directory. Confirm source hash and IDE compatibility before simulation.</div>

### PC network / PG-PC interface

Native CODESYS Simulation is not a physical download target. Do not assign a plant IP, scan industrial gateways, connect a real controller or import GSD/EDS for this software-only project. Any later hardware implementation requires a new independently reviewed design.


## 4. System architecture & BOM

**Conceptual architecture:** Operator / watch list → Native PLC_PRG (20 ms) → FK / IK and joint trajectory → GVL_Robot coherent snapshot → Native HMI | Local JSON bridge | Blender

| Component | Model | Specification | Qty |
| --- | --- | --- | --- |
| Development workstation | Windows compatible | CODESYS + optional Blender | 1 |
| Virtual PLC application | Control Win x64 descriptor | Native ST math; 20 ms | 1 |
| Six-axis robot | Academic 6R model | h=.42 m, L1=.62 m, L2=.48 m, Lt=.16 m | 1 virtual |
| Conveyors and gripper | Blender model | Two stations + virtual gripper | 2 + 1 virtual |
| HMI / Trace | VISU_Main / TRACE_ROBOT | 72 HMI elements; 10 channels configured | 1 each |

### Communication topology

Local workstation → native CODESYS IDE → built-in virtual application → native HMI / telemetry. No external plant IP or physical bus; optional local JSON file to Blender only.


## 5. I/O allocation & tag table

All listed addresses are symbolic variables in GVL_Robot.decl.st. Physical %I, %Q and %M addresses are N/A; there is no physical I/O mapping.

| Address | Actual tag(s) | IEC type | Function |
| --- | --- | --- | --- |
| Unmapped | Start, Stop, Reset, Pause, Resume, Home | BOOL | Native command requests |
| Unmapped | AutoMode, MoveCartesian | BOOL | Automatic repeat or Cartesian command |
| Unmapped | SimPartMissing, SimGripperFault | BOOL | Virtual fault fixtures |
| Unmapped | CommandX, CommandY, CommandZ | LREAL | Requested TCP in metres |
| Unmapped | CommandYaw, CommandPitch, CommandRoll | LREAL | Requested orientation (deg) |
| Unmapped | Joint,Target,Velocity | ARRAY[1..6] OF LREAL | Joint angles/targets/rates |
| Unmapped | TCPX,TCPY,TCPZ,Yaw,Pitch,Roll | LREAL | Computed pose |
| Unmapped | State,Phase,Fault,IKFault | INT | State and fault diagnostics |
| Unmapped | Active,Paused,Gripped,PartPlaced,IKValid | BOOL | Virtual state flags |
| Unmapped | Cycles,Seq,SnapBegin,SnapEnd | UDINT | Counters and snapshot integrity |

<div style="background:#FEF2F2;border-left:4px solid #D32F2F;padding:10px">The I/O table is not a wiring schedule. Do not map these virtual symbols to live outputs or protection circuits.</div>


## 6. Control philosophy & sequence of operations

| Mode / command | Actual semantics |
| --- | --- |
| Automatic | AutoMode TRUE; START executes six waypoint cycle, grasp at phase 3, release and count at phase 6. |
| Manual Cartesian | Pulse MoveCartesian with valid pose in GVL_Robot; one target trajectory, not jogging or real axis motion. |
| Maintenance / test | No dedicated maintenance selector. Isolated harness TestExecute measures FK/IK without movement. HOME returns virtual park pose. |
| STOP / RESET / PAUSE | STOP freezes active trajectory; RESET initializes stopped state and does not automatically restart; PAUSE/RESUME hold/release progression. |

### Sequence

1. RESET or open stopped → verify park and no virtual fault.

2. Select START AUTO or enter custom Cartesian command.

3. Validate IK for manual command; reject invalid pose.

4. Generate synchronized quintic time segment with bounded theoretical peak rate and acceleration.

5. Advance segment at 20 ms; handle virtual pick/place, repeat automatic cycle.

6. Latch coherent 100 ms snapshot; render native HMI and optional Blender.

7. STOP; logout. RESET after faults only after correcting fixture.

### GitHub Mermaid flowchart (source code)

~~~mermaid
flowchart TD
 A[Stopped or reset] --> B{Start / Home / Cartesian}
 B --> C[Validate target]
 C -->|Invalid| F[Virtual fault; hold]
 C -->|Valid| D[Quintic joint segment]
 D --> E[FK and HMI / snapshot]
 E -->|Auto phase| D
 E -->|Stop / fault| F
 F --> A
~~~


## 7. PLC program structure & calculations

Native IEC 61131-3 object hierarchy. OB/FC/FB/DB and Siemens SCL addresses are not applicable to this CODESYS project. The primary language is actual Structured Text, not Ladder Diagram.

| Object | Type | Responsibility |
| --- | --- | --- |
| GVL_Robot | Global variables | Commands, measured-by-model values, snapshots |
| F_Atan2 | FUNCTION / ST | Quadrant-aware angle |
| FB_Forward | FUNCTION_BLOCK / ST | Joint angles to TCP/orientation |
| FB_Inverse | FUNCTION_BLOCK / ST | Single-branch IK, reject invalid/singular pose |
| PLC_PRG | PROGRAM / ST | State machine, movement, snapshot, test triggers |
| MainTask | Cyclic 20 ms | Calls program; 5 scans per nominal 100 ms snapshot |
| VISU_Main / TRACE_ROBOT | Native Visualization / Trace | HMI live evidence; Trace UI capture unverified |

### Engineering model

Wrist: rho=L1 cos(q2)+L2 cos(q2+q3); xw=rho cos(q1); yw=rho sin(q1); zw=h+L1 sin(q2)+L2 sin(q2+q3). TCP=pw+R[Lt,0,0]ᵀ.

q3=acos(c3) with c3=(rho²+(zw−h)²−L1²−L2²)/(2L1L2); one analytic branch only.

Quintic s(u)=10u³−15u⁴+6u⁵. T≥max(0.5 s,1.875 Δq/60,√(5.774 Δq/120)); rate/acceleration limits are theoretical joint segment values, not servo validation.

### Timing and counters

20 ms cyclic MainTask. Timing is software-cycle or logical-model based. Counters and HMI telemetry use actual named globals; no real sensor or motor timing claim.


## 8. Key logic excerpts & explanation

~~~st
IF request AND GVL_Robot.Fault=0 THEN
 q0:=GVL_Robot.Joint; maxDelta:=0;
 FOR i:=1 TO 6 DO maxDelta:=MAX(maxDelta,ABS(GVL_Robot.Target[i]-q0[i])); END_FOR;
 (* Peak speed = 1.875*delta/T, peak acceleration approx 5.774*delta/T^2. *)
 duration:=MAX(0.5,MAX(1.875*maxDelta/60.0,SQRT(5.774*maxDelta/120.0)));
 t:=0; GVL_Robot.Progress:=0; GVL_Robot.MoveTime:=duration;
 GVL_Robot.Active:=TRUE; GVL_Robot.Paused:=FALSE; GVL_Robot.State:=20;
END_IF;
IF GVL_Robot.Fault<>0 THEN GVL_Robot.Active:=FALSE; GVL_Robot.State:=90; END_IF;
IF GVL_Robot.Paused THEN GVL_Robot.State:=30; ELSIF GVL_Robot.Active THEN GVL_Robot.State:=20; END_IF;
~~~

Exact excerpt: Source/PLC_PRG.impl.st (lines 60–69). Movement is accepted only on a valid request with zero fault. The target is captured, max joint delta calculated, and duration enforces theoretical joint-space peak rate and acceleration constraints. STOP/Pause are software flags, not real safety-rated braking.

![Actual native ST editor; original application code.](https://raw.githubusercontent.com/iamprince3/AXIOM6-Robot-Simulation/main/Screenshots/AXIOM6_NATIVE_ST_PLC_PRG.png)


## 9. Safety interlocks & alarm troubleshooting

<div style="background:#FEF2F2;border-left:4px solid #D32F2F;padding:10px">Virtual STOP and alarm logic are software controls, not a safety PLC, physical E-Stop, SIL/PL function or electrical protection. Do not use on real equipment.</div>

| Code | Trigger / meaning | Cause / documented disposition | Operator action |
| --- | --- | --- | --- |
| 101 | Nonfinite or out-of-domain command | Invalid requested pose | Correct pose; RESET while stopped |
| 102 | Wrist near base axis | Base singularity | Choose a separated reachable target; reset |
| 103 | Unreachable wrist | Outside modeled reach | Select valid target; reset |
| 104 | Straight/folded arm | Arm singularity | Choose alternate pose; reset |
| 105 | Wrist gimbal singularity | Degenerate wrist orientation | Change orientation; reset |
| 106 | Joint limit | Single branch outside limits | Choose bounded pose; reset |
| 201 | Injected gripper fault | Virtual failure asserted | Clear fixture; stop/reset |
| 202 | Part absent | SimPartMissing fixture | Clear fixture; stop/reset |


## 10. New PC commissioning SOP

1. Clone repository into a new separate folder; preserve original and checksums.

2. Install exact official CODESYS and compatible device. Install Blender separately if desired.

3. Open AXIOM6.project; verify MainTask 20 ms and objects; compare imports in RESTORE.md if reconstructing.

4. Build offline. Resolve official dependencies; compare compiler output with historical 0-error/0-warning log.

5. Check Online > Simulation. Do not select physical target, scan real PLC network or set production IP.

6. Login and Run isolated simulator. Open VISU_Main; verify default stopped status.

7. START AUTO, STOP, RESET and HOME; confirm cycle, joint values and no fault. Custom pose via watch-list only.

8. Optional actual pipeline: run Verification/Run_Demo.py via native CODESYS scripting on a disposable copy only; open .blend and local read-only Live_PLC_Twin.py. Verify atomic JSON path and snapshot coherence.

9. Stop and logout; disable test flags. Save independent run logs without overwriting historical evidence.

<div style="background:#F0FDF4;border-left:4px solid #2E7D32;padding:10px">Signoff only after new machine build and simulator results are actually obtained. Historical pass counts are not proof of a new PC restore.</div>

### Commissioning record (complete during execution)

| Check | New computer evidence |
| --- | --- |
| File / checksum | Pending new restore |
| IDE and device descriptor | Pending |
| Actual compile result | Pending |
| Simulation confirmed | Pending |
| STOP / logout confirmed | Pending |


## 11. Troubleshooting log & lessons learned

Historical issues are identified where documented. Other rows are operator troubleshooting guidance, not invented incident history.

| Issue | Cause or observed boundary | Corrective action |
| --- | --- | --- |
| Device/version mismatch | Native import may fail | Install the exact official descriptor and resolve standard libraries; rebuild. |
| Initial historical attempts | Earlier attempts retained in Checkpoints | Use final native results, not failed checkpoint as proof of final behavior. |
| Pose target rejected | Fault 101–106 | Correct nonfinite or unreachable command, avoid singularity; reset then retry. |
| Blender pose frozen | Stale/invalid snapshot | Check actual simulator frame stream and absolute local path; no synthetic replacement. |
| No SoftMotion command | Entitlement not confirmed | Use native ST model; no SMC/CNC/OPC UA claim. |
| Concurrent simulator | Shared runtime conflict risk | Close and log out other CODESYS sessions before dedicated verification. |

### Lessons learned

Keep engineering calculations, virtual commands and measured-by-model telemetry separate. Capture native UI images with actual tags and maintain exact source hashes. Do not count compiled visualization configuration as observed UI/runtime performance. Preserve initial failed attempts separately from final acceptance.


## 12. HMI screenshots & final conclusion

![Actual running CODESYS native visualization.](https://raw.githubusercontent.com/iamprince3/AXIOM6-Robot-Simulation/main/Screenshots/AXIOM6_NATIVE_HMI_Live.png)

Conclusion: Native IEC 61131-3 ST computes single-branch analytical inverse kinematics, forward kinematics, quintic joint trajectories and a repeated virtual pick-and-place sequence. A read-only local JSON bridge supplies actual simulator angles to the Blender pivot hierarchy.

<div style="background:#F0FDF4;border-left:4px solid #2E7D32;padding:10px">Historical simulator results above are recorded evidence, not physical commissioning. Exact verified native AXIOM6.project is public; source export and separate Blender model included. Fresh-clone hash verification is not fresh native compilation.</div>

### Scalability / next stage

Add licensed motion components, independent collision and trajectory validation, GUI trace acquisition and physical safety engineering only in a separate authorized stage.

![Actual Blender render of native PLC telemetry; geometric model, not a factory photo.](https://raw.githubusercontent.com/iamprince3/AXIOM6-Robot-Simulation/main/Screenshots/Blender_Final_Native_Pose_Render.png)

### Source and supporting evidence

Repository snapshot: aab508917f8448626e6e1fd3789c5d75fc8e7fd9. The hyperlinks below point to the original source evidence.

[Source: README.md](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/aab508917f8448626e6e1fd3789c5d75fc8e7fd9/README.md)

[Source: RESTORE.md](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/aab508917f8448626e6e1fd3789c5d75fc8e7fd9/RESTORE.md)

[Source: Verification/Native_Functional_Results.json](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/aab508917f8448626e6e1fd3789c5d75fc8e7fd9/Verification/Native_Functional_Results.json)

[Source: Verification/Blender_Final_Geometry_Validation.json](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/aab508917f8448626e6e1fd3789c5d75fc8e7fd9/Verification/Blender_Final_Geometry_Validation.json)

[Source: Documentation/AXIOM6_Expanded_Technical_Report.pdf](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/aab508917f8448626e6e1fd3789c5d75fc8e7fd9/Documentation/AXIOM6_Expanded_Technical_Report.pdf)

[Source: Documentation/AXIOM6_Engineering_Presentation.pptx](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/aab508917f8448626e6e1fd3789c5d75fc8e7fd9/Documentation/AXIOM6_Engineering_Presentation.pptx)

[Source: Documentation/AXIOM6_Actual_Run_33sec.mp4](https://github.com/iamprince3/AXIOM6-Robot-Simulation/blob/aab508917f8448626e6e1fd3789c5d75fc8e7fd9/Documentation/AXIOM6_Actual_Run_33sec.mp4)

## Appendix A. Native acceptance records

Rows transcribed from Verification/Native_Functional_Results.json. Long fields excerpted and marked; consult the original JSON for complete observations. These historical results were not repeated in this document generation.

| ID | Expected / test | Observed (excerpt) | Status |
| --- | --- | --- | --- |
| T01 | Built-in isolated virtual target | True | PASS |
| T02 | Native stopped default | [0.0, false] | PASS |
| T03 | Initial six joints | [0.0, 20.0, 60.0, 0.0, -30.0, 0.0] | PASS |
| T04 | Independent initial FK position | [0.6112373272352828, 0.0, 1.25511102963352] | PASS |
| T05 | Heartbeat frame stream updates | 8 | PASS |
| T06 | 6R FK-IK roundtrip pose 1 | [true, 0.0, 1.7075472925031877e-06, 0.0] | PASS |
| T07 | Cartesian command 1 endpoint and branch | {"fault": 0.0, "q": [20.000000000008228, 14.999999999569804, 55.00000000058086, 9.99999999991812, -24.999999999907256, 40.00000000048162], "tc… [full JSON] | PASS |
| T08 | 6R FK-IK roundtrip pose 2 | [true, 7.850462293418876e-17, 0.0, 0.0] | PASS |
| T09 | Cartesian command 2 endpoint and branch | {"fault": 0.0, "q": [-34.999999999994714, 5.000000000416094, 74.99999999950185, -20.000000000058535, -45.000000000113666, -29.999999999481147]… [full JSON] | PASS |
| T10 | 6R FK-IK roundtrip pose 3 | [true, 5.551115123125783e-17, 0.0, 0.0] | PASS |
| T11 | Cartesian command 3 endpoint and branch | {"fault": 0.0, "q": [55.00000000001072, 32.000000000004604, 48.000000000038774, 27.000000000041684, -19.999999999735888, 34.99999999955344], "… [full JSON] | PASS |
| T12 | 6R FK-IK roundtrip pose 4 | [true, 0.0, 1.2074182697257333e-06, 0.0] | PASS |
| T13 | Cartesian command 4 endpoint and branch | {"fault": 0.0, "q": [-69.99999999997263, -11.999999999965667, 84.99999999995313, 50.000000000061746, -34.99999999998689, -50.00000000007909], … [full JSON] | PASS |
| T14 | 6R FK-IK roundtrip pose 5 | [true, 2.3263411494723067e-16, 0.0, 0.0] | PASS |
| T15 | Cartesian command 5 endpoint and branch | {"fault": 0.0, "q": [9.99999999997903, 45.00000000015094, 34.99999999968542, -35.00000000008579, -55.00000000014274, 75.00000000046313], "tcp"… [full JSON] | PASS |
| T16 | Native HMI preset command 1 payload | [0.0, [0.7999999999999999, 0.10000000000000002, 0.8499999999999999]] | PASS |
| T17 | Native HMI preset command 2 payload | [0.0, [0.5999999999999999, -0.25, 0.74]] | PASS |
| T18 | Quintic maximum native sampled axis rate | 59.956185649159 | PASS |
| T19 | Out-of-workspace target rejected | [103.0, [-21.97537485829223, -22.37501071094782, 119.76439483056888, -6.775414487327694, 67.21174964486974, -27.764271601627186]] | PASS |
| T20 | Fault latch blocks start | [103.0, false] | PASS |
| T21 | Reset clears fault, no restart | [0.0, false] | PASS |
| T22 | Out-of-domain command rejected | 101.0 | PASS |
| T23 | Base-axis singular target rejected | 102.0 | PASS |
| T24 | Straight-arm singular target rejected | 104.0 | PASS |
| T25 | Pause freezes all six joints | [true, 30.0, [-21.621928183035674, -21.693461169867117, 118.80315859283462, -6.666440340607852, 65.64821910537195, -27.317717695184392]] | PASS |
| T26 | Resume yields actual new pose | [false, [-4.455147918438513, 14.042978993674048, 65.35509264167263, -0.3434113876181799, -27.682099342769234, -0.27023399963535155]] | PASS |
| T27 | Home endpoint | [0.0, 20.0, 60.0, 0.0, -30.0, 0.0] | PASS |
| T28 | Automatic start and motion | [true, 2.0] | PASS |
| T29 | Simulated pick confirms gripper | true | PASS |
| T30 | Pick-place cycle counter | [1.0, false] | PASS |
| T31 | STOP holds robot | [false, 0.0, [45.0, 0.15427691998506177, 76.78339807875886, -15.0, -37.40357692500933, -5.0]] | PASS |
| T32 | Injected gripper failure latches | [201.0, false] | PASS |
| T33 | Missing virtual part prevents grip | [202.0, false] | PASS |
| T34 | Safe final state | [false, 0.0, false] | PASS |
| T35 | Coherent telemetry sequence | 161 | PASS |
| T36 | Finite actual PLC positions | 161 | PASS |
| T37 | Native archive restore object check | ["PLC_PRG", "Taskkonfiguration", "MainTask", "PLC_PRG", "VISU_TASK", "VisuElems.Visu_Prg", "Library Manager", "GVL_Robot", "F_Atan2", "FB_Forw… [full JSON] | PASS |
