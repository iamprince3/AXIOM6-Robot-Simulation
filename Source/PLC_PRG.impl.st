(* Virtual-only software controller; no physical axis/fieldbus mapping. *)
GVL_Robot.Seq:=GVL_Robot.Seq+1;
GVL_Robot.PartPlaced:=FALSE;
request:=FALSE;
FOR i:=1 TO 6 DO qold[i]:=GVL_Robot.Joint[i]; END_FOR;
IF GVL_Robot.Reset THEN
    GVL_Robot.State:=0; GVL_Robot.Active:=FALSE; GVL_Robot.Paused:=FALSE;
    GVL_Robot.Fault:=0; GVL_Robot.Gripped:=FALSE; GVL_Robot.Phase:=0; GVL_Robot.Progress:=0;
    GVL_Robot.Start:=FALSE; GVL_Robot.Home:=FALSE; GVL_Robot.MoveCartesian:=FALSE;
ELSIF GVL_Robot.Stop THEN
    GVL_Robot.State:=0; GVL_Robot.Active:=FALSE; GVL_Robot.Paused:=FALSE;
    GVL_Robot.Start:=FALSE; GVL_Robot.Home:=FALSE; GVL_Robot.MoveCartesian:=FALSE;
ELSIF GVL_Robot.Fault<>0 THEN
    GVL_Robot.State:=90; GVL_Robot.Active:=FALSE; GVL_Robot.Paused:=FALSE;
ELSIF GVL_Robot.Active AND GVL_Robot.SimGripperFault THEN
    GVL_Robot.Fault:=201;
ELSIF GVL_Robot.Pause AND GVL_Robot.Active THEN
    GVL_Robot.Paused:=TRUE;
ELSIF GVL_Robot.Resume AND GVL_Robot.Active THEN
    GVL_Robot.Paused:=FALSE;
ELSIF NOT GVL_Robot.Active THEN
    IF GVL_Robot.Home THEN
        GVL_Robot.Phase:=0;
        FOR i:=1 TO 6 DO GVL_Robot.Target[i]:=points[1,i]; END_FOR;
        request:=TRUE;
    ELSIF GVL_Robot.MoveCartesian THEN
        ik(x:=GVL_Robot.CommandX,y:=GVL_Robot.CommandY,z:=GVL_Robot.CommandZ,yaw:=GVL_Robot.CommandYaw,pitch:=GVL_Robot.CommandPitch,roll:=GVL_Robot.CommandRoll);
        GVL_Robot.IKValid:=ik.valid; GVL_Robot.IKFault:=ik.fault;
        IF ik.valid THEN
            GVL_Robot.Phase:=-1;
            GVL_Robot.Target:=ik.q; request:=TRUE;
        ELSE GVL_Robot.Fault:=ik.fault;
        END_IF;
    ELSIF GVL_Robot.Start AND GVL_Robot.AutoMode THEN
        GVL_Robot.Phase:=2; GVL_Robot.Gripped:=FALSE;
        FOR i:=1 TO 6 DO GVL_Robot.Target[i]:=points[2,i]; END_FOR;
        request:=TRUE;
    END_IF;
END_IF;
IF GVL_Robot.Active AND NOT GVL_Robot.Paused AND NOT GVL_Robot.Stop AND NOT GVL_Robot.Reset AND GVL_Robot.Fault=0 THEN
 t:=MIN(t+stepSeconds,duration);
 u:=t/duration; blendFactor:=10*u*u*u-15*u*u*u*u+6*u*u*u*u*u;
 FOR i:=1 TO 6 DO GVL_Robot.Joint[i]:=q0[i]+(GVL_Robot.Target[i]-q0[i])*blendFactor; END_FOR;
 GVL_Robot.Progress:=u;
 IF t>=duration THEN
    GVL_Robot.Joint:=GVL_Robot.Target;
    IF GVL_Robot.Phase<=0 THEN GVL_Robot.Active:=FALSE; GVL_Robot.State:=10;
    ELSIF GVL_Robot.Phase=3 AND GVL_Robot.SimPartMissing THEN GVL_Robot.Fault:=202;
    ELSE
       IF GVL_Robot.Phase=3 THEN GVL_Robot.Gripped:=TRUE; END_IF;
       IF GVL_Robot.Phase=6 THEN
          GVL_Robot.Gripped:=FALSE; GVL_Robot.PartPlaced:=TRUE; GVL_Robot.Cycles:=GVL_Robot.Cycles+1;
       END_IF;
       IF GVL_Robot.Phase=7 THEN GVL_Robot.Phase:=2; ELSE GVL_Robot.Phase:=GVL_Robot.Phase+1; END_IF;
       FOR i:=1 TO 6 DO GVL_Robot.Target[i]:=points[GVL_Robot.Phase,i]; END_FOR;
       request:=TRUE;
    END_IF;
 END_IF;
END_IF;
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
GVL_Robot.MaxSpeed:=0;
FOR i:=1 TO 6 DO
 GVL_Robot.Velocity[i]:=(GVL_Robot.Joint[i]-qold[i])/stepSeconds;
 GVL_Robot.MaxSpeed:=MAX(GVL_Robot.MaxSpeed,ABS(GVL_Robot.Velocity[i]));
END_FOR;
fk(q:=GVL_Robot.Joint);
GVL_Robot.TCPX:=fk.x; GVL_Robot.TCPY:=fk.y; GVL_Robot.TCPZ:=fk.z;
GVL_Robot.Yaw:=fk.yaw; GVL_Robot.Pitch:=fk.pitch; GVL_Robot.Roll:=fk.roll;
GVL_Robot.ElbowX:=fk.elbow_x; GVL_Robot.ElbowY:=fk.elbow_y; GVL_Robot.ElbowZ:=fk.elbow_z;
GVL_Robot.WristX:=fk.wrist_x; GVL_Robot.WristY:=fk.wrist_y; GVL_Robot.WristZ:=fk.wrist_z;
tfk(q:=GVL_Robot.Target);
GVL_Robot.PositionError:=SQRT(EXPT(fk.x-tfk.x,2)+EXPT(fk.y-tfk.y,2)+EXPT(fk.z-tfk.z,2));
err:=0;
FOR j:=1 TO 3 DO FOR k:=1 TO 3 DO err:=err+fk.RotMat[j,k]*tfk.RotMat[j,k]; END_FOR; END_FOR;
GVL_Robot.OrientationError:=ACOS(LIMIT(-1.0,(err-1.0)/2.0,1.0))/0.017453292519943295;
(* Independent commissioning request tests analytic FK/IK without moving cell *)
IF GVL_Robot.TestExecute THEN
 tfk(q:=GVL_Robot.TestQ);
 tik(x:=tfk.x,y:=tfk.y,z:=tfk.z,yaw:=tfk.yaw,pitch:=tfk.pitch,roll:=tfk.roll);
 GVL_Robot.TestValid:=tik.valid; GVL_Robot.TestFault:=tik.fault; GVL_Robot.TestIK:=tik.q;
 IF tik.valid THEN
  checkfk(q:=tik.q);
  GVL_Robot.TestPosError:=SQRT(EXPT(checkfk.x-tfk.x,2)+EXPT(checkfk.y-tfk.y,2)+EXPT(checkfk.z-tfk.z,2));
  err:=0;
  FOR j:=1 TO 3 DO FOR k:=1 TO 3 DO err:=err+checkfk.RotMat[j,k]*tfk.RotMat[j,k]; END_FOR; END_FOR;
  GVL_Robot.TestRotError:=ACOS(LIMIT(-1.0,(err-1.0)/2.0,1.0))/0.017453292519943295;
 ELSE GVL_Robot.TestPosError:=-1; GVL_Robot.TestRotError:=-1;
 END_IF;
END_IF;
GVL_Robot.Start:=FALSE; GVL_Robot.Stop:=FALSE; GVL_Robot.Reset:=FALSE; GVL_Robot.Pause:=FALSE;
GVL_Robot.Resume:=FALSE; GVL_Robot.Home:=FALSE; GVL_Robot.MoveCartesian:=FALSE; GVL_Robot.TestExecute:=FALSE;

(* 100 ms coherent read-only observer frame, begin/end sequence guard *)
IF GVL_Robot.Seq MOD 5 = 0 THEN
 GVL_Robot.SnapBegin:=GVL_Robot.Seq;
 GVL_Robot.SnapJoint:=GVL_Robot.Joint;
 GVL_Robot.SnapX:=GVL_Robot.TCPX; GVL_Robot.SnapY:=GVL_Robot.TCPY; GVL_Robot.SnapZ:=GVL_Robot.TCPZ;
 GVL_Robot.SnapYaw:=GVL_Robot.Yaw; GVL_Robot.SnapPitch:=GVL_Robot.Pitch; GVL_Robot.SnapRoll:=GVL_Robot.Roll;
 GVL_Robot.SnapSpeed:=GVL_Robot.MaxSpeed; GVL_Robot.SnapState:=GVL_Robot.State; GVL_Robot.SnapPhase:=GVL_Robot.Phase;
 GVL_Robot.SnapFault:=GVL_Robot.Fault; GVL_Robot.SnapCycles:=GVL_Robot.Cycles; GVL_Robot.SnapGripped:=GVL_Robot.Gripped;GVL_Robot.SnapActive:=GVL_Robot.Active;
 GVL_Robot.PacketJoint:=UDINT_TO_STRING(GVL_Robot.SnapBegin);
 GVL_Robot.PacketJoint:=CONCAT(CONCAT(GVL_Robot.PacketJoint,'|'),LREAL_TO_STRING(GVL_Robot.SnapJoint[1]));
 GVL_Robot.PacketJoint:=CONCAT(CONCAT(GVL_Robot.PacketJoint,'|'),LREAL_TO_STRING(GVL_Robot.SnapJoint[2]));
 GVL_Robot.PacketJoint:=CONCAT(CONCAT(GVL_Robot.PacketJoint,'|'),LREAL_TO_STRING(GVL_Robot.SnapJoint[3]));
 GVL_Robot.PacketJoint:=CONCAT(CONCAT(GVL_Robot.PacketJoint,'|'),LREAL_TO_STRING(GVL_Robot.SnapJoint[4]));
 GVL_Robot.PacketJoint:=CONCAT(CONCAT(GVL_Robot.PacketJoint,'|'),LREAL_TO_STRING(GVL_Robot.SnapJoint[5]));
 GVL_Robot.PacketJoint:=CONCAT(CONCAT(GVL_Robot.PacketJoint,'|'),LREAL_TO_STRING(GVL_Robot.SnapJoint[6]));
 GVL_Robot.PacketPose:=UDINT_TO_STRING(GVL_Robot.SnapBegin);
 GVL_Robot.PacketPose:=CONCAT(CONCAT(GVL_Robot.PacketPose,'|'),LREAL_TO_STRING(GVL_Robot.SnapX));
 GVL_Robot.PacketPose:=CONCAT(CONCAT(GVL_Robot.PacketPose,'|'),LREAL_TO_STRING(GVL_Robot.SnapY));
 GVL_Robot.PacketPose:=CONCAT(CONCAT(GVL_Robot.PacketPose,'|'),LREAL_TO_STRING(GVL_Robot.SnapZ));
 GVL_Robot.PacketPose:=CONCAT(CONCAT(GVL_Robot.PacketPose,'|'),LREAL_TO_STRING(GVL_Robot.SnapYaw));
 GVL_Robot.PacketPose:=CONCAT(CONCAT(GVL_Robot.PacketPose,'|'),LREAL_TO_STRING(GVL_Robot.SnapPitch));
 GVL_Robot.PacketPose:=CONCAT(CONCAT(GVL_Robot.PacketPose,'|'),LREAL_TO_STRING(GVL_Robot.SnapRoll));
 GVL_Robot.PacketStatus:=UDINT_TO_STRING(GVL_Robot.SnapBegin);
 GVL_Robot.PacketStatus:=CONCAT(CONCAT(GVL_Robot.PacketStatus,'|'),LREAL_TO_STRING(GVL_Robot.SnapSpeed));
 GVL_Robot.PacketStatus:=CONCAT(CONCAT(GVL_Robot.PacketStatus,'|'),INT_TO_STRING(GVL_Robot.SnapState));
 GVL_Robot.PacketStatus:=CONCAT(CONCAT(GVL_Robot.PacketStatus,'|'),INT_TO_STRING(GVL_Robot.SnapPhase));
 GVL_Robot.PacketStatus:=CONCAT(CONCAT(GVL_Robot.PacketStatus,'|'),INT_TO_STRING(GVL_Robot.SnapFault));
 GVL_Robot.PacketStatus:=CONCAT(CONCAT(GVL_Robot.PacketStatus,'|'),UDINT_TO_STRING(GVL_Robot.SnapCycles));
 GVL_Robot.PacketStatus:=CONCAT(CONCAT(GVL_Robot.PacketStatus,'|'),BOOL_TO_STRING(GVL_Robot.SnapGripped));
 GVL_Robot.PacketStatus:=CONCAT(CONCAT(GVL_Robot.PacketStatus,'|'),BOOL_TO_STRING(GVL_Robot.SnapActive));
 GVL_Robot.SnapEnd:=GVL_Robot.SnapBegin;
END_IF;

