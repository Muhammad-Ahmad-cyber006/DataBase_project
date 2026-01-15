
-- Function: Calculate Mission Duration
CREATE OR REPLACE FUNCTION calculate_mission_duration(p_start_date DATE,p_end_date DATE) 
RETURN NUMBER
IS
BEGIN
IF p_start_date IS NULL THEN
RETURN NULL;
END IF;
IF p_end_date IS NULL THEN
RETURN ROUND(SYSDATE - p_start_date);
ELSE
RETURN ROUND(p_end_date - p_start_date);
END IF;
END calculate_mission_duration;


-- Function: Check Personnel Eligibility for Promotion
CREATE OR REPLACE FUNCTION check_promotion_eligibility(p_personnel_id VARCHAR2,p_target_rank_id NUMBER) 
RETURN VARCHAR2
IS
v_current_rank_id NUMBER;
v_time_in_rank NUMBER;
v_min_time_required NUMBER;
v_criteria_met VARCHAR2(10) := 'NO';
BEGIN
SELECT Rank_ID
INTO v_current_rank_id
FROM Personnel
WHERE Personnel_ID = p_personnel_id;
IF p_target_rank_id <= v_current_rank_id THEN
RETURN 'NO';
END IF;
SELECT NVL(ROUND(SYSDATE - Start_Date), 0)
INTO v_time_in_rank
FROM RankHistory
WHERE Personnel_ID = p_personnel_id
AND Rank_ID = v_current_rank_id
AND End_Date IS NULL;
SELECT MIN_TIME_IN_RANK
INTO v_min_time_required
FROM PromotionRule
WHERE Rank_ID = p_target_rank_id;
IF v_time_in_rank >= v_min_time_required THEN
v_criteria_met := 'YES';
END IF;
RETURN v_criteria_met;
EXCEPTION
WHEN NO_DATA_FOUND THEN
RETURN 'NO';
WHEN OTHERS THEN
RETURN 'NO';
END check_promotion_eligibility;
/

-- Function: Get Commander Subordinates Count
CREATE OR REPLACE FUNCTION get_commander_subordinates(p_commander_id VARCHAR2)
RETURN NUMBER
IS
v_count NUMBER;
BEGIN
SELECT Subordinates_Count
INTO v_count
FROM Commander
WHERE Personnel_ID = p_commander_id;

RETURN NVL(v_count, 0);
EXCEPTION
WHEN NO_DATA_FOUND THEN
RETURN 0;
END get_commander_subordinates;
/

-- Function: Get Mission Status Description
CREATE OR REPLACE FUNCTION get_mission_status_desc(p_status VARCHAR2)
RETURN VARCHAR2
IS
BEGIN
CASE p_status
WHEN 'PLANNED' THEN RETURN 'Mission is in planning phase';
WHEN 'ACTIVE' THEN RETURN 'Mission is currently ongoing';
WHEN 'COMPLETED' THEN RETURN 'Mission completed successfully';
WHEN 'FAILED' THEN RETURN 'Mission failed to achieve objectives';
WHEN 'CANCELLED' THEN RETURN 'Mission was cancelled before completion';
ELSE RETURN 'Unknown status';
END CASE;
END get_mission_status_desc;
/

