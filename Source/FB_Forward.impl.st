(* Joint chain: world Rz(q1), local Ry(-q2), local Ry(-q3), Rz(q4), Ry(q5), Rx(q6). *)
a := q[1]*deg; b := q[2]*deg; c := q[3]*deg;
d := q[4]*deg; e := q[5]*deg; f := q[6]*deg;
ang := b+c;
elbow_x := l1*COS(b)*COS(a);
elbow_y := l1*COS(b)*SIN(a);
elbow_z := h + l1*SIN(b);
rho := l1*COS(b)+l2*COS(ang);
wrist_x := rho*COS(a); wrist_y := rho*SIN(a);
wrist_z := h+l1*SIN(b)+l2*SIN(ang);
A03[1,1]:=COS(a)*COS(ang); A03[1,2]:=-SIN(a); A03[1,3]:=-COS(a)*SIN(ang);
A03[2,1]:=SIN(a)*COS(ang); A03[2,2]:= COS(a); A03[2,3]:=-SIN(a)*SIN(ang);
A03[3,1]:=SIN(ang); A03[3,2]:=0; A03[3,3]:=COS(ang);
W[1,1]:=COS(d)*COS(e); W[1,2]:=COS(d)*SIN(e)*SIN(f)-SIN(d)*COS(f); W[1,3]:=COS(d)*SIN(e)*COS(f)+SIN(d)*SIN(f);
W[2,1]:=SIN(d)*COS(e); W[2,2]:=SIN(d)*SIN(e)*SIN(f)+COS(d)*COS(f); W[2,3]:=SIN(d)*SIN(e)*COS(f)-COS(d)*SIN(f);
W[3,1]:=-SIN(e); W[3,2]:=COS(e)*SIN(f); W[3,3]:=COS(e)*COS(f);
FOR i:=1 TO 3 DO
 FOR j:=1 TO 3 DO
  RotMat[i,j]:=0.0;
  FOR k:=1 TO 3 DO RotMat[i,j]:=RotMat[i,j]+A03[i,k]*W[k,j]; END_FOR;
 END_FOR;
END_FOR;
x:=wrist_x+tool*RotMat[1,1]; y:=wrist_y+tool*RotMat[2,1]; z:=wrist_z+tool*RotMat[3,1];
pitch:=ASIN(LIMIT(-1.0,-RotMat[3,1],1.0))/deg;
orientationSingular:=ABS(COS(pitch*deg))<0.000001;
IF NOT orientationSingular THEN
 yaw:=F_Atan2(y:=RotMat[2,1],x:=RotMat[1,1])/deg;
 roll:=F_Atan2(y:=RotMat[3,2],x:=RotMat[3,3])/deg;
ELSE
 yaw:=F_Atan2(y:=-RotMat[1,2],x:=RotMat[2,2])/deg; roll:=0.0;
END_IF;

