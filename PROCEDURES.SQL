

-- Procedure: Promote Personnel
CREATE OR REPLACE PROCEDURE promote_personnel(p_personnel_id VARCHAR2,p_new_rank_id NUMBER)
IS
v_current_rank_id NUMBER;
v_eligible VARCHAR2(10);
BEGIN
SELECT Rank_ID
INTO v_current_rank_id
FROM Personnel
WHERE Personnel_ID = p_personnel_id;
v_eligible := check_promotion_eligibility(p_personnel_id, p_new_rank_id);
IF v_eligible = 'YES' THEN
INSERT INTO RankHistory(RANKHISTORY_ID, PERSONNEL_ID, OLD_RANK_ID, START_DATE, DAY_OF_PROMOTION)
VALUES(RankHistory_seq.NEXTVAL, p_personnel_id, v_current_rank_id, SYSDATE, SYSDATE);
UPDATE Personnel
SET Rank_ID = p_new_rank_id
WHERE Personnel_ID = p_personnel_id;
COMMIT;
DBMS_OUTPUT.PUT_LINE('Personnel promoted successfully');
ELSE
RAISE_APPLICATION_ERROR(-20030, 'Personnel not eligible for promotion');
END IF;
EXCEPTION
WHEN NO_DATA_FOUND THEN
RAISE_APPLICATION_ERROR(-20001, 'Personnel not found');
WHEN OTHERS THEN
ROLLBACK;
RAISE;
END promote_personnel;

 CREATE SEQUENCE RANKHISTORY_SEQ  
 MINVALUE 1 
 MAXVALUE 999999999999999999999999999 
 INCREMENT BY 1 
 START WITH 3 
 NOCACHE  
 NOCYCLE ;
-- Procedure: Generate Personnel Report
CREATE OR REPLACE PROCEDURE generate_personnel_report(p_base_id VARCHAR2 DEFAULT NULL)
IS
CURSOR c_personnel IS
SELECT
p.Personnel_ID,
p.First_Name || ' ' || p.Last_Name AS Full_Name,
r.Name AS Rank_Name,
b.Name AS Base_Name,
p.Status,
TRUNC(MONTHS_BETWEEN(SYSDATE, p.Date_of_Birth) / 12) AS Age
FROM Personnel p
JOIN Rank r ON r.Rank_ID = p.Rank_ID
JOIN Base b ON b.Base_ID = p.Base_ID
WHERE p.Base_ID = NVL(p_base_id, p.Base_ID)
ORDER BY p.Base_ID, p.Rank_ID;
v_report_line VARCHAR2(500);
BEGIN
DBMS_OUTPUT.PUT_LINE('PERSONNEL REPORT');
DBMS_OUTPUT.PUT_LINE('================');
FOR rec IN c_personnel LOOP
v_report_line :=rec.Personnel_ID || ' | ' ||rec.Full_Name || ' | ' ||rec.Rank_Name || ' | ' ||rec.Base_Name || ' | ' ||rec.Status || ' | ' ||rec.Age || ' years';
DBMS_OUTPUT.PUT_LINE(v_report_line);
END LOOP;
EXCEPTION
WHEN OTHERS THEN
RAISE;
END generate_personnel_report;

-- Procedure: Retire Personnel
CREATE OR REPLACE PROCEDURE retire_personnel(p_personnel_id VARCHAR2)
IS
v_personnel_exists NUMBER;
BEGIN
SELECT COUNT(*) INTO v_personnel_exists
FROM Personnel
WHERE Personnel_ID = p_personnel_id;
IF v_personnel_exists = 0 THEN
RAISE_APPLICATION_ERROR(-20003, 'Personnel not found');
END IF;
UPDATE Personnel
SET Status = 'RETIRED',
Base_ID = NULL
WHERE Personnel_ID = p_personnel_id;
COMMIT;
DBMS_OUTPUT.PUT_LINE('Personnel retired successfully');
EXCEPTION
WHEN OTHERS THEN
ROLLBACK;
RAISE;
END retire_personnel;
/