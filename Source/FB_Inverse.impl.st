valid:=FALSE; fault:=0;
(* Bounds also reject NaN via negated comparisons; infinity exceeds limits. *)
IF NOT ((ABS(x)<=2.0) AND (ABS(y)<=2.0) AND (ABS(z)<=2.0) AND (ABS(yaw)<=180.0) AND (ABS(pitch)<=90.0) AND (ABS(roll)<=180.0)) THEN
 fault:=101; RETURN;
END_IF;
d:=yaw*deg; e:=pitch*deg; f:=roll*deg;
RotMat[1,1]:=COS(d)*COS(e); RotMat[1,2]:=COS(d)*SIN(e)*SIN(f)-SIN(d)*COS(f); RotMat[1,3]:=COS(d)*SIN(e)*COS(f)+SIN(d)*SIN(f);
RotMat[2,1]:=SIN(d)*COS(e); RotMat[2,2]:=SIN(d)*SIN(e)*SIN(f)+COS(d)*COS(f); RotMat[2,3]:=SIN(d)*SIN(e)*COS(f)-COS(d)*SIN(f);
RotMat[3,1]:=-SIN(e); RotMat[3,2]:=COS(e)*SIN(f); RotMat[3,3]:=COS(e)*COS(f);
wX:=x-tool*RotMat[1,1]; wY:=y-tool*RotMat[2,1]; wZ:=z-tool*RotMat[3,1];
rho:=SQRT(wX*wX+wY*wY); zr:=wZ-h;
IF rho<0.03 THEN fault:=102; RETURN; END_IF;
c3:=(rho*rho+zr*zr-l1*l1-l2*l2)/(2.0*l1*l2);
IF (c3>1.0000001) OR (c3< -1.0000001) THEN fault:=103; RETURN; END_IF;
c:=ACOS(LIMIT(-1.0,c3,1.0));
IF ABS(SIN(c))<0.0005 THEN fault:=104; RETURN; END_IF;
a:=F_Atan2(y:=wY,x:=wX);
b:=F_Atan2(y:=zr,x:=rho)-F_Atan2(y:=l2*SIN(c),x:=l1+l2*COS(c));
q[1]:=a/deg; q[2]:=b/deg; q[3]:=c/deg; t:=b+c;
A03[1,1]:=COS(a)*COS(t); A03[1,2]:=-SIN(a); A03[1,3]:=-COS(a)*SIN(t);
A03[2,1]:=SIN(a)*COS(t); A03[2,2]:= COS(a); A03[2,3]:=-SIN(a)*SIN(t);
A03[3,1]:=SIN(t); A03[3,2]:=0; A03[3,3]:=COS(t);
FOR i:=1 TO 3 DO
 FOR j:=1 TO 3 DO
  W[i,j]:=0;
  FOR k:=1 TO 3 DO W[i,j]:=W[i,j]+A03[k,i]*RotMat[k,j]; END_FOR;
 END_FOR;
END_FOR;
e:=ASIN(LIMIT(-1.0,-W[3,1],1.0));
IF ABS(COS(e))<0.0001 THEN fault:=105; RETURN; END_IF;
q[4]:=F_Atan2(y:=W[2,1],x:=W[1,1])/deg;
q[5]:=e/deg; q[6]:=F_Atan2(y:=W[3,2],x:=W[3,3])/deg;
IF (ABS(q[1])>170.0) OR (q[2]< -95.0) OR (q[2]>100.0) OR (q[3]<2.0) OR (q[3]>155.0) OR (ABS(q[4])>180.0) OR (ABS(q[5])>85.0) OR (ABS(q[6])>180.0) THEN
 fault:=106; RETURN;
END_IF;
valid:=TRUE;

