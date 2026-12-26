IF ABS(x) < eps THEN
    IF y > eps THEN F_Atan2 := pi/2.0;
    ELSIF y < -eps THEN F_Atan2 := -pi/2.0;
    ELSE F_Atan2 := 0.0; END_IF;
ELSE
    F_Atan2 := ATAN(y/x);
    IF x < 0.0 THEN
        IF y >= 0.0 THEN F_Atan2 := F_Atan2 + pi;
        ELSE F_Atan2 := F_Atan2 - pi; END_IF;
    END_IF;
END_IF;

