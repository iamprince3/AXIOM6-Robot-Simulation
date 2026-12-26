FUNCTION_BLOCK FB_Forward
VAR_INPUT
    q : ARRAY[1..6] OF LREAL;
END_VAR
VAR_OUTPUT
    x,y,z,yaw,pitch,roll : LREAL;
    RotMat : ARRAY[1..3,1..3] OF LREAL;
    wrist_x,wrist_y,wrist_z,elbow_x,elbow_y,elbow_z : LREAL;
    orientationSingular : BOOL;
END_VAR
VAR
    a,b,c,d,e,f,rho,ang : LREAL;
    A03,W : ARRAY[1..3,1..3] OF LREAL;
    i,j,k : INT;
END_VAR
VAR CONSTANT
    deg : LREAL := 0.017453292519943295;
    h : LREAL := 0.42;
    l1 : LREAL := 0.62;
    l2 : LREAL := 0.48;
    tool : LREAL := 0.16;
END_VAR

