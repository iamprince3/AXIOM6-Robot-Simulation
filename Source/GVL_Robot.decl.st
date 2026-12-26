VAR_GLOBAL
    Start, Stop, Reset, Pause, Resume, MoveCartesian, Home : BOOL;
    SimPartMissing, SimGripperFault : BOOL;
    AutoMode : BOOL := TRUE;
    State : INT := 0;
    Phase : INT := 0;
    Fault : INT := 0;
    Active, Paused, Gripped, PartPlaced, IKValid : BOOL;
    Seq, Cycles : UDINT := 0;
    Joint : ARRAY[1..6] OF LREAL := [0.0, 20.0, 60.0, 0.0, -30.0, 0.0];
    Target : ARRAY[1..6] OF LREAL;
    Velocity : ARRAY[1..6] OF LREAL;
    TCPX,TCPY,TCPZ,Yaw,Pitch,Roll : LREAL;
    ElbowX,ElbowY,ElbowZ,WristX,WristY,WristZ : LREAL;
    CommandX : LREAL := 0.80;
    CommandY : LREAL := 0.10;
    CommandZ : LREAL := 0.85;
    CommandYaw : LREAL := 30.0;
    CommandPitch : LREAL := -15.0;
    CommandRoll : LREAL := 10.0;
    IKFault : INT;
    PositionError, OrientationError, Progress, MoveTime, MaxSpeed : LREAL;
    TestQ : ARRAY[1..6] OF LREAL := [20.0,15.0,55.0,10.0,-25.0,40.0];
    TestExecute : BOOL;
    TestValid : BOOL;
    TestFault : INT;
    TestPosError, TestRotError : LREAL;
    TestIK : ARRAY[1..6] OF LREAL;
    SnapBegin,SnapEnd : UDINT;
    SnapJoint : ARRAY[1..6] OF LREAL;
    SnapX,SnapY,SnapZ,SnapYaw,SnapPitch,SnapRoll,SnapSpeed : LREAL;
    SnapState,SnapPhase,SnapFault : INT;
    SnapCycles : UDINT;
    SnapGripped,SnapActive : BOOL;
    PacketJoint,PacketPose,PacketStatus : STRING(255);
END_VAR



