

-- View: Base Roster  Shows all personnel assigned to each base
CREATE OR REPLACE VIEW base_roster AS
SELECT
b.Base_ID,b.Name AS Base_Name,b.Location,c.Name AS Country,p.Personnel_ID,
p.First_Name || ' ' || p.Last_Name AS Full_Name,
p.Status,
r.Name AS Rank_Name,
p.Date_Joined
FROM Base b
LEFT JOIN Country c ON c.Country_ID = b.Country_ID
LEFT JOIN Personnel p ON p.Base_ID = b.Base_ID
LEFT JOIN Rank r ON r.Rank_ID = p.Rank_ID
ORDER BY b.Base_ID, p.Personnel_ID;

-- View: Mission Assignment Summary  Shows mission details with assigned personnel count
CREATE OR REPLACE VIEW mission_assignment AS
SELECT
m.Mission_ID,m.Base_ID,b.Name AS Base_Name,m.Commander_ID,
p.First_Name || ' ' || p.Last_Name AS Commander_Name,
m.Start_Date,
m.End_Date,
m.Mission_Status,
COUNT(a.Personnel_ID) AS Assigned_Personnel_Count,
e.Name AS Approved_By_Elder
FROM Mission m
LEFT JOIN Base b ON b.Base_ID = m.Base_ID
LEFT JOIN Personnel p ON p.Personnel_ID = m.Commander_ID
LEFT JOIN Assignment a ON a.Mission_ID = m.Mission_ID
LEFT JOIN FiveElder e ON e.Elder_ID = m.Approved_by_Elder_ID
GROUP BY m.Mission_ID, m.Base_ID, b.Name, m.Commander_ID, p.First_Name, p.Last_Name, 
 m.Start_Date, m.End_Date, m.Mission_Status, e.Name;

-- Select statment Personnel by Role  Shows personnel grouped by their roles

SELECT
r.Role_Name,
COUNT(p.Personnel_ID) AS Personnel_Count,
COUNT(CASE WHEN p.Status = 'ACTIVE' THEN 1 END) AS Active_Count,
COUNT(CASE WHEN p.Status = 'INACTIVE' THEN 1 END) AS Inactive_Count,
COUNT(CASE WHEN p.Status = 'RETIRED' THEN 1 END) AS Retired_Count
FROM Role r
LEFT JOIN Personnel_Role pr ON pr.Role_ID = r.Role_ID
LEFT JOIN Personnel p ON p.Personnel_ID = pr.Personnel_ID
GROUP BY r.Role_Name
ORDER BY r.Role_Name;

-- View: Base Personnel Summary  Shows personnel count by base
CREATE OR REPLACE VIEW base_personnel_summary AS
SELECT
b.Base_ID,
b.Name AS Base_Name,
b.Location,
b.No_of_Personnel,
COUNT(p.Personnel_ID) AS Actual_Count,
COUNT(CASE WHEN p.Status = 'ACTIVE' THEN 1 END) AS Active_Personnel,
COUNT(CASE WHEN s.Personnel_ID IS NOT NULL THEN 1 END) AS Soldiers,
COUNT(CASE WHEN m.Personnel_ID IS NOT NULL THEN 1 END) AS Medics,
COUNT(CASE WHEN d.Personnel_ID IS NOT NULL THEN 1 END) AS Drivers,
COUNT(CASE WHEN c.Personnel_ID IS NOT NULL THEN 1 END) AS Commanders
FROM Base b
LEFT JOIN Personnel p ON p.Base_ID = b.Base_ID
LEFT JOIN Soldier s ON s.Personnel_ID = p.Personnel_ID
LEFT JOIN Medic m ON m.Personnel_ID = p.Personnel_ID
LEFT JOIN Driver d ON d.Personnel_ID = p.Personnel_ID
LEFT JOIN Commander c ON c.Personnel_ID = p.Personnel_ID
GROUP BY b.Base_ID, b.Name, b.Location, b.No_of_Personnel
ORDER BY b.Base_ID;

-- View: Mission Vehicle Assignment  Shows vehicles assigned to missions
CREATE OR REPLACE VIEW mission_vehicle_assignment AS
SELECT
mv.Mission_ID,
m.Mission_Status,
mv.V_ID,
v.Name AS Vehicle_Name,
v.Type AS Vehicle_Type,
mv.Role AS Mission_Role,
mv.Driver_ID,
p.First_Name || ' ' || p.Last_Name AS Driver_Name,
mv.Assignment_Date,
mv.Status AS Assignment_Status
FROM MissionVehicle mv
JOIN Mission m ON m.Mission_ID = mv.Mission_ID
JOIN Vehicle v ON v.V_ID = mv.V_ID
LEFT JOIN Personnel p ON p.Personnel_ID = mv.Driver_ID
ORDER BY mv.Mission_ID, mv.V_ID;

--Select statment Supply Inventory Status  Shows supply items with their inventory status

SELECT
si.SupplyItem_ID,
si.Name AS Supply_Name,
si.Quantity,
si.Category,
i.Inventory_ID,
i.Base_ID,
b.Name AS Base_Name,
i.Category AS Inventory_Category,
i.Last_Audit_Date,
i.Next_Audit_Date,
CASE 
WHEN si.Quantity < 50 THEN 'LOW'
WHEN si.Quantity < 200 THEN 'MEDIUM'
ELSE 'HIGH'
END AS Stock_Level
FROM Supply_Item si
JOIN Inventory i ON i.Inventory_ID = si.Inventory_ID
JOIN Base b ON b.Base_ID = i.Base_ID
ORDER BY i.Base_ID, si.Category, si.Name;

-- View: Commander Performance  Shows commander statistics
CREATE OR REPLACE VIEW commander_performance AS
SELECT
c.Personnel_ID,
p.First_Name || ' ' || p.Last_Name AS Commander_Name,
c.Years_of_Service,
c.Mission_Lead,
c.Strategic_Level,
c.Subordinates_Count,
e.Name AS Supervising_Elder,
COUNT(m.Mission_ID) AS Total_Missions,
COUNT(CASE WHEN m.Mission_Status = 'COMPLETED' THEN 1 END) AS Completed_Missions,
COUNT(CASE WHEN m.Mission_Status = 'ACTIVE' THEN 1 END) AS Active_Missions,
ROUND(COUNT(CASE WHEN m.Mission_Status = 'COMPLETED' THEN 1 END) * 100.0 / NVL(COUNT(m.Mission_ID), 0), 2) AS Success_Rate
FROM Commander c
JOIN Personnel p ON p.Personnel_ID = c.Personnel_ID
LEFT JOIN FiveElder e ON e.Elder_ID = c.Supervising_Elder_ID
LEFT JOIN Mission m ON m.Commander_ID = c.Personnel_ID
GROUP BY c.Personnel_ID, p.First_Name, p.Last_Name, c.Years_of_Service, 
 c.Mission_Lead, c.Strategic_Level, c.Subordinates_Count, e.Name
ORDER BY c.Mission_Lead DESC;

-- Select Statment Active Missions Detail - Shows all active missions with full details
SELECT
m.Mission_ID,
m.Mission_Status,
b.Name AS Base_Name,
b.Location AS Base_Location,
p.First_Name || ' ' || p.Last_Name AS Commander_Name,
m.Start_Date,
m.End_Date,
CASE 
WHEN m.End_Date IS NULL THEN ROUND(SYSDATE - m.Start_Date)
ELSE ROUND(m.End_Date - m.Start_Date)
END AS Duration_Days,
COUNT(a.Personnel_ID) AS Assigned_Personnel,
COUNT(mv.V_ID) AS Assigned_Vehicles,
e.Name AS Approved_By_Elder
FROM Mission m
JOIN Base b ON b.Base_ID = m.Base_ID
LEFT JOIN Personnel p ON p.Personnel_ID = m.Commander_ID
LEFT JOIN Assignment a ON a.Mission_ID = m.Mission_ID
LEFT JOIN MissionVehicle mv ON mv.Mission_ID = m.Mission_ID
LEFT JOIN FiveElder e ON e.Elder_ID = m.Approved_by_Elder_ID
WHERE m.Mission_Status IN ('ACTIVE', 'PLANNED')
GROUP BY m.Mission_ID, m.Mission_Status, b.Name, b.Location, p.First_Name, p.Last_Name,
 m.Start_Date, m.End_Date, e.Name
ORDER BY m.Start_Date DESC;

-- View: Personnel Specialization  Shows personnel with their specializations
CREATE OR REPLACE VIEW personnel_specialization AS
SELECT
p.Personnel_ID,
p.First_Name || ' ' || p.Last_Name AS Full_Name,
r.Name AS Rank_Name,
b.Name AS Base_Name,
p.Status,
CASE 
WHEN s.Personnel_ID IS NOT NULL THEN 'Soldier'
WHEN m.Personnel_ID IS NOT NULL THEN 'Medic'
WHEN d.Personnel_ID IS NOT NULL THEN 'Driver'
WHEN c.Personnel_ID IS NOT NULL THEN 'Commander'
ELSE 'General'
END AS Personnel_Type,
NVL(s.Specialization, NVL(m.Medical_Expertise, NVL(d.Vehicle_Specialization, c.Special_Training))) AS Specialization,
NVL(s.Missions_Completed, NVL(m.Mission_Assisted, NVL(d.Missions_Assigned, c.Mission_Lead))) AS Mission_Count,
NVL(s.Experience_in_Years, NVL(m.Experience_in_Years, NVL(d.Year_of_Experience, c.Years_of_Service))) AS Experience_Years
FROM Personnel p
LEFT JOIN Rank r ON r.Rank_ID = p.Rank_ID
LEFT JOIN Base b ON b.Base_ID = p.Base_ID
LEFT JOIN Soldier s ON s.Personnel_ID = p.Personnel_ID
LEFT JOIN Medic m ON m.Personnel_ID = p.Personnel_ID
LEFT JOIN Driver d ON d.Personnel_ID = p.Personnel_ID
LEFT JOIN Commander c ON c.Personnel_ID = p.Personnel_ID
ORDER BY p.Personnel_ID;

-- View: Base Inventory Summary - Shows inventory summary by base
CREATE OR REPLACE VIEW base_inventory_summary AS
SELECT
b.Base_ID,
b.Name AS Base_Name,
NVL(inv.Total_Inventories,0) AS Total_Inventories,
NVL(sup.Total_Supply_Items,0) AS Total_Supply_Items,
NVL(sup.Total_Quantity,0) AS Total_Quantity,
NVL(inv.Medical_Inventories,0) AS Medical_Inventories,
NVL(inv.Weapon_Inventories,0) AS Weapon_Inventories,
NVL(inv.Vehicle_Inventories,0) AS Vehicle_Inventories,
inv.Oldest_Audit,
inv.Next_Audit_Due
FROM Base b
LEFT JOIN (
SELECT Base_ID,
COUNT(*) AS Total_Inventories,
COUNT(CASE WHEN Category='Medical' THEN 1 END) AS Medical_Inventories,
COUNT(CASE WHEN Category='Weapons' THEN 1 END) AS Weapon_Inventories,
COUNT(CASE WHEN Category='Vehicle Supplies' THEN 1 END) AS Vehicle_Inventories,
MIN(Last_Audit_Date) AS Oldest_Audit,
MAX(Next_Audit_Date) AS Next_Audit_Due
FROM Inventory
GROUP BY Base_ID
) inv ON inv.Base_ID=b.Base_ID
LEFT JOIN (
SELECT i.Base_ID,
COUNT(si.SupplyItem_ID) AS Total_Supply_Items,
SUM(si.Quantity) AS Total_Quantity
FROM Inventory i
JOIN Supply_Item si ON si.Inventory_ID=i.Inventory_ID
GROUP BY i.Base_ID
) sup ON sup.Base_ID=b.Base_ID
ORDER BY b.Base_ID;

-- View: Mission Success Rate by Commander - Shows success rates
CREATE OR REPLACE VIEW mission_success_rate AS
SELECT
c.Personnel_ID,
p.First_Name || ' ' || p.Last_Name AS Commander_Name,
COUNT(m.Mission_ID) AS Total_Missions,
COUNT(CASE WHEN m.Mission_Status = 'COMPLETED' THEN 1 END) AS Successful_Missions,
COUNT(CASE WHEN m.Mission_Status = 'FAILED' THEN 1 END) AS Failed_Missions,
COUNT(CASE WHEN m.Mission_Status = 'CANCELLED' THEN 1 END) AS Cancelled_Missions,
ROUND(COUNT(CASE WHEN m.Mission_Status = 'COMPLETED' THEN 1 END) * 100.0 / NULLIF(COUNT(m.Mission_ID), 0), 2) AS Success_Rate_Percent,
AVG(CASE WHEN m.End_Date IS NOT NULL AND m.Start_Date IS NOT NULL 
THEN m.End_Date - m.Start_Date END) AS Avg_Mission_Duration_Days
FROM Commander c
JOIN Personnel p ON p.Personnel_ID = c.Personnel_ID
LEFT JOIN Mission m ON m.Commander_ID = c.Personnel_ID
GROUP BY c.Personnel_ID, p.First_Name, p.Last_Name
HAVING COUNT(m.Mission_ID) > 0
ORDER BY Success_Rate_Percent DESC;
-- Select  Personnel Deployment History - Shows assignment history
SELECT
p.Personnel_ID,
p.First_Name || ' ' || p.Last_Name AS Full_Name,
m.Mission_ID,
m.Mission_Status,
b.Name AS Base_Name,
a.Role_in_Mission,
a.Assignment_Date,
m.Start_Date AS Mission_Start,
m.End_Date AS Mission_End,
CASE 
WHEN m.End_Date IS NOT NULL THEN ROUND(m.End_Date - m.Start_Date)
WHEN m.Mission_Status = 'ACTIVE' THEN ROUND(SYSDATE - m.Start_Date)
ELSE NULL
END AS Mission_Duration_Days
FROM Personnel p
JOIN Assignment a ON a.Personnel_ID = p.Personnel_ID
JOIN Mission m ON m.Mission_ID = a.Mission_ID
JOIN Base b ON b.Base_ID = m.Base_ID
ORDER BY a.Assignment_Date DESC, p.Personnel_ID;

-- View: Vehicle Utilization Report - Shows vehicle usage statistics
CREATE OR REPLACE VIEW vehicle_utilization AS
SELECT
v.V_ID,
v.Name AS Vehicle_Name,
v.Type AS Vehicle_Type,
b.Name AS Base_Name,
v.Status,
v.Capacity,
v.Range_km,
COUNT(mv.Mission_ID) AS Total_Missions,
COUNT(CASE WHEN mv.Status = 'RETURNED' THEN 1 END) AS Completed_Assignments,
COUNT(CASE WHEN mv.Status = 'IN_USE' THEN 1 END) AS Active_Assignments,
COUNT(CASE WHEN mv.Status = 'DAMAGED' THEN 1 END) AS Damage_Incidents,
MIN(mv.Assignment_Date) AS First_Assignment,
MAX(mv.Assignment_Date) AS Last_Assignment
FROM Vehicle v
LEFT JOIN Base b ON b.Base_ID = v.Base_ID
LEFT JOIN MissionVehicle mv ON mv.V_ID = v.V_ID
GROUP BY v.V_ID, v.Name, v.Type, b.Name, v.Status, v.Capacity, v.Range_km
ORDER BY Total_Missions DESC;

-- View: Supply Consumption Report - Shows supply usage across missions
CREATE OR REPLACE VIEW supply_consumption AS
SELECT
si.SupplyItem_ID,si.Name AS Supply_Name,
si.Category,b.Name AS Base_Name,
SUM(ms.Quantity_Used) AS Total_Consumed,
si.Quantity AS Current_Stock,
COUNT(DISTINCT ms.Mission_ID) AS Missions_Used_In,
MIN(ms.Assignment_Date) AS First_Used,
MAX(ms.Assignment_Date) AS Last_Used,
CASE 
WHEN si.Quantity = 0 THEN 'OUT_OF_STOCK'
WHEN si.Quantity < 50 THEN 'LOW_STOCK'
WHEN si.Quantity < 200 THEN 'MEDIUM_STOCK'
ELSE 'HIGH_STOCK'
END AS Stock_Status
FROM Supply_Item si
JOIN Inventory i ON i.Inventory_ID = si.Inventory_ID
JOIN Base b ON b.Base_ID = i.Base_ID
LEFT JOIN Mission_Supply ms ON ms.SupplyItem_ID = si.SupplyItem_ID
GROUP BY si.SupplyItem_ID, si.Name, si.Category, b.Name, si.Quantity
ORDER BY Total_Consumed DESC NULLS LAST;


-- View: Rank Promotion History - Shows promotion timeline
CREATE OR REPLACE VIEW rank_promotion_history AS
SELECT p.Personnel_ID, p.First_Name || ' ' || p.Last_Name AS Full_Name,
 p.Rank_ID AS Current_Rank_ID, r.Name AS Current_Rank,
 rh.OLD_RANK_ID AS Previous_Rank_ID, r2.Name AS Previous_Rank,
 rh.START_DATE AS Previous_Rank_Start_Date, rh.DAY_OF_PROMOTION AS Promotion_Date,
 ROUND(rh.DAY_OF_PROMOTION - rh.START_DATE) AS Days_in_Previous_Rank
FROM Personnel p
JOIN Rank r ON r.Rank_ID = p.Rank_ID
LEFT JOIN RankHistory rh ON rh.PERSONNEL_ID = p.PERSONNEL_ID
LEFT JOIN Rank r2 ON r2.Rank_ID = rh.OLD_RANK_ID
ORDER BY p.PERSONNEL_ID, rh.START_DATE DESC;

-- View: Base Operational Status - Shows operational readiness
CREATE OR REPLACE VIEW base_operational_status AS
SELECT 
b.Base_ID,b.Name,b.Location,b.No_of_Personnel,
NVL(p.Active_Personnel, 0) AS Active_Personnel,
NVL(v.Total_Vehicles, 0) AS Total_Vehicles,
NVL(v.Available_Vehicles, 0) AS Available_Vehicles,
NVL(m.Active_Missions, 0) AS Active_Missions,
NVL(i.Total_Inventories, 0) AS Total_Inventories,
CASE 
WHEN NVL(p.Active_Personnel, 0) >= 10 
AND NVL(v.Available_Vehicles, 0) >= 2 
THEN 'OPERATIONAL'
WHEN NVL(p.Active_Personnel, 0) >= 5 
THEN 'LIMITED'
ELSE 'NON_OPERATIONAL'
END AS Operational_Status
FROM Base b
LEFT JOIN (SELECT Base_ID, COUNT(*) AS Active_Personnel FROM Personnel WHERE Status = 'ACTIVE'GROUP BY Base_ID) p ON b.Base_ID = p.Base_ID
LEFT JOIN (SELECT Base_ID,COUNT(*) AS Total_Vehicles,COUNT(CASE WHEN Status = 'AVAILABLE' THEN 1 END) AS Available_Vehicles FROM Vehicle GROUP BY Base_ID) v ON b.Base_ID = v.Base_ID
LEFT JOIN (SELECT Base_ID, COUNT(*) AS Active_Missions FROM Mission WHERE Mission_Status = 'ACTIVE'GROUP BY Base_ID) m ON b.Base_ID = m.Base_ID
LEFT JOIN ( SELECT Base_ID, COUNT(*) AS Total_Inventories FROM Inventory
GROUP BY Base_ID) i ON b.Base_ID = i.Base_ID
ORDER BY b.Base_ID;

--Select Statment Personnel by Rank and Base - Shows distribution

SELECT
r.Rank_ID,
r.Name AS Rank_Name,
r.Clearance_Level,
b.Base_ID,
b.Name AS Base_Name,
COUNT(p.Personnel_ID) AS Personnel_Count,
COUNT(CASE WHEN p.Status = 'ACTIVE' THEN 1 END) AS Active_Count,
ROUND(AVG(FLOOR(MONTHS_BETWEEN(SYSDATE, p.Date_of_Birth) / 12))) AS Avg_Age,
ROUND(AVG(FLOOR(MONTHS_BETWEEN(SYSDATE, p.Date_Joined) / 12))) AS Avg_Years_of_Service
FROM Rank r
CROSS JOIN Base b
LEFT JOIN Personnel p ON p.Rank_ID = r.Rank_ID AND p.Base_ID = b.Base_ID
GROUP BY r.Rank_ID, r.Name, r.Clearance_Level, b.Base_ID, b.Name
HAVING COUNT(p.Personnel_ID) > 0
ORDER BY r.Rank_ID, b.Base_ID;

