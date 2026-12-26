FUNCTION_BLOCK FB_Inverse
VAR_INPUT
    x,y,z,yaw,pitch,roll : LREAL;
END_VAR
VAR_OUTPUT
    q : ARRAY[1..6] OF LREAL;
    valid : BOOL;
    fault : INT;
END_VAR
VAR
    a,b,c,d,e,f,t,wX,wY,wZ,rho,zr,c3 : LREAL;
    A03,RotMat,W : ARRAY[1..3,1..3] OF LREAL;
    i,j,k : INT;
END_VAR
VAR CONSTANT
    deg : LREAL := 0.017453292519943295;
    h : LREAL := 0.42;
    l1 : LREAL := 0.62;
    l2 : LREAL := 0.48;
    tool : LREAL := 0.16;
END_VAR

