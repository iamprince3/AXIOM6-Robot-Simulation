PROGRAM PLC_PRG
VAR
    fk,tfk,checkfk : FB_Forward;
    ik,tik : FB_Inverse;
    q0,qold,checkq : ARRAY[1..6] OF LREAL;
    points : ARRAY[1..7,1..6] OF LREAL := [0.0,20.0,60.0,0.0,-30.0,0.0,
      -45.0,10.0,65.0,15.0,-30.0,5.0,
      -45.0,-15.0,85.0,15.0,-50.0,5.0,
      -45.0,10.0,65.0,15.0,-30.0,5.0,
      45.0,20.0,65.0,-15.0,-25.0,-5.0,
      45.0,-12.0,84.0,-15.0,-45.0,-5.0,
      45.0,20.0,65.0,-15.0,-25.0,-5.0];
    i,j,k : INT;
    t,duration,delta,maxDelta,u,blendFactor,err : LREAL;
    request : BOOL;
END_VAR
VAR CONSTANT
    stepSeconds : LREAL := 0.02;
END_VAR

