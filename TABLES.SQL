-- TABLE 1: Country
CREATE TABLE Country (
Country_ID VARCHAR2(10) PRIMARY KEY,
Name VARCHAR2(100) NOT NULL UNIQUE,
No_of_Bases NUMBER,
Date_Establishment DATE DEFAULT SYSDATE,
CONSTRAINT chk_country_id CHECK (REGEXP_LIKE(Country_ID, '^C[0-9]{3}$'))
);


-- TABLE 2: Duty
CREATE TABLE Duty (
Duty_ID NUMBER PRIMARY KEY,
Name VARCHAR2(100) NOT NULL UNIQUE
);

-- TABLE 3: PayGrade
CREATE TABLE PayGrade (
Pay_Grade VARCHAR2(10) PRIMARY KEY,
Base_Sal DECIMAL(10,2) NOT NULL,
Max_Sal DECIMAL(10,2) NOT NULL,
CONSTRAINT chk_paygrade_sal CHECK (Max_Sal >= Base_Sal)
);

-- TABLE 4: RankCategory
CREATE TABLE RankCategory (
RankCategory_ID NUMBER PRIMARY KEY,
Name VARCHAR2(50) NOT NULL UNIQUE
);

-- TABLE 5: Rank
CREATE TABLE Rank (
Rank_ID NUMBER PRIMARY KEY,
Name VARCHAR2(50) NOT NULL UNIQUE,
Clearance_Level VARCHAR2(20),
Pay_Grade VARCHAR2(10),
RankCategory_ID NUMBER,
CONSTRAINT fk_rank_paygrade FOREIGN KEY (Pay_Grade) REFERENCES PayGrade(Pay_Grade) ON DELETE CASCADE,
CONSTRAINT fk_rank_category FOREIGN KEY (RankCategory_ID) REFERENCES RankCategory(RankCategory_ID) ON DELETE CASCADE,
CONSTRAINT chk_clearance_level CHECK (Clearance_Level IN ('LOW', 'MEDIUM', 'HIGH', 'TOP_SECRET'))
);


-- TABLE 6: RankHistory
CREATE TABLE RankHistory (
RankHistory_ID NUMBER PRIMARY KEY,
Personnel_ID VARCHAR2(20) NOT NULL,
Old_Rank_ID NUMBER NOT NULL,
Start_Date DATE NOT NULL,
Day_of_Promotion DATE,
CONSTRAINT fk_rankhistory_personnel FOREIGN KEY (personnel_ID) REFERENCES Personnel(personnel_id) ON DELETE CASCADE,
CONSTRAINT fk_rankhistory_rank FOREIGN KEY (Old_Rank_ID) REFERENCES Rank(Rank_ID) ON DELETE CASCADE,
CONSTRAINT chk_rankhistory_dates CHECK (Day_Of_Promotion IS NULL OR Day_Of_Promotion >= Start_Date)
);


-- TABLE 7: PromotionRule
CREATE TABLE PromotionRule (
PR_ID NUMBER PRIMARY KEY,
Rank_ID NUMBER NOT NULL,
Criteria VARCHAR2(500),
MIN_TIME_IN_RANK NUMBER,
CONSTRAINT fk_promotionrule_rank FOREIGN KEY (Rank_ID) REFERENCES Rank(Rank_ID) ON DELETE CASCADE,
CONSTRAINT chk_min_time CHECK (MIN_TIME_IN_RANK > 0)
);


-- TABLE 8: FiveElder
CREATE TABLE FiveElder (
Elder_ID VARCHAR2(10) PRIMARY KEY,
Name VARCHAR2(100) NOT NULL,
Council_pos VARCHAR2(50),
Domain VARCHAR2(100),
Years_active NUMBER DEFAULT 0,
CONSTRAINT chk_years_active CHECK (Years_active >= 0),
CONSTRAINT chk_elder_id_format CHECK (REGEXP_LIKE(Elder_ID, '^E[0-9]{3}$'))
);


-- TABLE 9: Role
CREATE TABLE Role (
Role_ID NUMBER PRIMARY KEY,
Role_Name VARCHAR2(50) NOT NULL UNIQUE,
Description VARCHAR2(500)
);


-- TABLE 10: BaseRole
CREATE TABLE BaseRole (
BaseRole_ID NUMBER PRIMARY KEY,
Base_ID VARCHAR2(20) NOT NULL,
Duty_ID NUMBER NOT NULL,
Allowed_Rank_ID NUMBER,
Allowed_RoleID NUMBER,
CONSTRAINT fk_baserole_duty FOREIGN KEY (Duty_ID) REFERENCES Duty(Duty_ID) ON DELETE CASCADE,
CONSTRAINT fk_baserole_rank FOREIGN KEY (Allowed_Rank_ID) REFERENCES Rank(Rank_ID) ON DELETE SET NULL,
CONSTRAINT fk_baserole_role FOREIGN KEY (Allowed_RoleID) REFERENCES Role(Role_ID) ON DELETE CASCADE
);

-- TABLE 11: Base
CREATE TABLE Base(
Base_ID VARCHAR2(20) PRIMARY KEY,
Name VARCHAR2(100) NOT NULL UNIQUE,
Location VARCHAR2(200),
Date_Establishment DATE DEFAULT SYSDATE,
No_of_Personnel NUMBER DEFAULT 0,
Country_ID VARCHAR2(10) NOT NULL,
CONSTRAINT fk_base_country FOREIGN KEY (Country_ID) REFERENCES Country(Country_ID) ON DELETE CASCADE,
CONSTRAINT chk_personnel CHECK (No_of_Personnel >= 0),
CONSTRAINT chk_base_id_format CHECK (REGEXP_LIKE(Base_ID, '^B[0-9]{3}$'))
);


ALTER TABLE Base
ADD BaseRole_ID NUMBER;
ALTER TABLE Base
ADD CONSTRAINT fk_base_baserole FOREIGN KEY (BaseRole_ID) REFERENCES BaseRole(BaseRole_ID) ON DELETE SET NULL;
ADD CONSTRAINT fk_baserole_base FOREIGN KEY (Base_ID) REFERENCES Base(Base_ID) ON DELETE CASCADE;

-- TABLE 12: Personnel
CREATE TABLE Personnel (
Personnel_ID VARCHAR2(20) PRIMARY KEY,
First_Name VARCHAR2(50) NOT NULL,
Last_Name VARCHAR2(50) NOT NULL,
Date_of_Birth DATE,
Date_Joined DATE DEFAULT SYSDATE,
Rank_ID NUMBER,
Base_ID VARCHAR2(20),
Status VARCHAR2(20) DEFAULT 'ACTIVE',
CONSTRAINT fk_personnel_rank FOREIGN KEY (Rank_ID) REFERENCES Rank(Rank_ID) ON DELETE SET NULL,
CONSTRAINT fk_personnel_base FOREIGN KEY (Base_ID) REFERENCES Base(Base_ID) ON DELETE SET NULL,
CONSTRAINT chk_personnel_status CHECK (Status IN ('ACTIVE', 'INACTIVE', 'RETIRED', 'DECEASED'))
);



ALTER TABLE RankHistory
ADD CONSTRAINT fk_rankhistory_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE CASCADE;
-- TABLE 13: Personnel_Role
CREATE TABLE Personnel_Role (
Personnel_ID VARCHAR2(20),
Role_ID NUMBER,
Assigned_Date DATE DEFAULT SYSDATE,
PRIMARY KEY (Personnel_ID, Role_ID),
CONSTRAINT fk_pr_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE CASCADE,
CONSTRAINT fk_pr_role FOREIGN KEY (Role_ID) REFERENCES Role(Role_ID) ON DELETE CASCADE
);

-- TABLE 14: Soldier
CREATE TABLE Soldier (
Personnel_ID VARCHAR2(20) PRIMARY KEY,
Experience_in_Years NUMBER,
Specialization VARCHAR2(100),
Missions_Completed NUMBER DEFAULT 0,
Combat_Skills VARCHAR2(200),
Weapon_Expertise VARCHAR2(200),
Supervising_Commander_ID VARCHAR2(20),
CONSTRAINT fk_soldier_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE CASCADE,
CONSTRAINT fk_soldier_commander FOREIGN KEY (Supervising_Commander_ID) REFERENCES Personnel(Personnel_ID) ON DELETE SET NULL,
CONSTRAINT chk_soldier_missions CHECK (Missions_Completed >= 0),
CONSTRAINT chk_soldier_id_format CHECK (REGEXP_LIKE(Personnel_ID, '^S[0-9]{3}$'))
);

-- TABLE 15: Medic
CREATE TABLE Medic (
Personnel_ID VARCHAR2(20) PRIMARY KEY,
Experience_in_Years NUMBER,
Patients_Treated NUMBER DEFAULT 0,
Medical_Expertise VARCHAR2(200),
Certifications VARCHAR2(500),
Mission_Assisted NUMBER DEFAULT 0,
Supervising_Commander_ID VARCHAR2(20),
CONSTRAINT fk_medic_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE CASCADE,
CONSTRAINT fk_medic_commander FOREIGN KEY (Supervising_Commander_ID) REFERENCES Personnel(Personnel_ID) ON DELETE SET NULL,
CONSTRAINT chk_medic_patients CHECK (Patients_Treated >= 0),
CONSTRAINT chk_medic_missions CHECK (Mission_Assisted >= 0),
CONSTRAINT chk_medic_id_format CHECK (REGEXP_LIKE(Personnel_ID, '^M[0-9]{3}$'))
);


-- TABLE 16: Driver
CREATE TABLE Driver (
Personnel_ID VARCHAR2(20) PRIMARY KEY,
License_Type VARCHAR2(50),
Vehicle_Specialization VARCHAR2(200),
Year_of_Experience NUMBER,
Missions_Assigned NUMBER DEFAULT 0,
Safety_Record VARCHAR2(20),
Supervising_Commander_ID VARCHAR2(20),
CONSTRAINT fk_driver_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE CASCADE,
CONSTRAINT fk_driver_commander FOREIGN KEY (Supervising_Commander_ID) REFERENCES Personnel(Personnel_ID) ON DELETE SET NULL,
CONSTRAINT chk_driver_missions CHECK (Missions_Assigned >= 0),
CONSTRAINT chk_safety_record CHECK (Safety_Record IN ('EXCELLENT', 'GOOD', 'CLEAN', 'FAIR', 'POOR')),
CONSTRAINT chk_driver_id_format CHECK (REGEXP_LIKE(Personnel_ID, '^D[0-9]{3}$'))
);


-- TABLE 17: Commander
CREATE TABLE Commander (
Personnel_ID VARCHAR2(20) PRIMARY KEY,
Years_of_Service NUMBER,
Mission_Lead NUMBER DEFAULT 0,
Strategic_Level VARCHAR2(50),
Subordinates_Count NUMBER DEFAULT 0,
Special_Training VARCHAR2(500),
Supervising_Elder_ID VARCHAR2(10),
CONSTRAINT fk_commander_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE CASCADE,
CONSTRAINT fk_commander_elder FOREIGN KEY (Supervising_Elder_ID) REFERENCES FiveElder(Elder_ID) ON DELETE SET NULL,
CONSTRAINT chk_commander_missions CHECK (Mission_Lead >= 0),
CONSTRAINT chk_commander_subordinates CHECK (Subordinates_Count >= 0),
CONSTRAINT chk_strategic_level CHECK (Strategic_Level IN ('LOW', 'MEDIUM', 'HIGH', 'SUPREME')),
CONSTRAINT chk_commander_id_format CHECK (REGEXP_LIKE(Personnel_ID, '^C[0-9]{3}$'))
);


-- TABLE 18: Mission
CREATE TABLE Mission (
Mission_ID NUMBER PRIMARY KEY,
Base_ID VARCHAR2(20),
Commander_ID VARCHAR2(20),
Start_Date DATE NOT NULL,
End_Date DATE,
Approved_by_Elder_ID VARCHAR2(10),
Mission_Status VARCHAR2(20) DEFAULT 'PLANNED',
CONSTRAINT fk_mission_base FOREIGN KEY (Base_ID) REFERENCES Base(Base_ID) ON DELETE CASCADE,
CONSTRAINT fk_mission_commander FOREIGN KEY (Commander_ID) REFERENCES Personnel(Personnel_ID) ON DELETE SET NULL,
CONSTRAINT fk_mission_elder FOREIGN KEY (Approved_by_Elder_ID) REFERENCES FiveElder(Elder_ID) ON DELETE SET NULL,
CONSTRAINT chk_dates CHECK (End_Date IS NULL OR End_Date >= Start_Date),
CONSTRAINT chk_status CHECK (Mission_Status IN ('PLANNED', 'ACTIVE', 'COMPLETED', 'FAILED', 'CANCELLED'))
);


-- TABLE 19: Assignment
CREATE TABLE Assignment (
Personnel_ID VARCHAR2(20),
Mission_ID NUMBER,
Assignment_Date DATE DEFAULT SYSDATE,
Role_in_Mission VARCHAR2(100),
PRIMARY KEY (Personnel_ID, Mission_ID),
CONSTRAINT fk_assignment_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE CASCADE,
CONSTRAINT fk_assignment_mission FOREIGN KEY (Mission_ID) REFERENCES Mission(Mission_ID) ON DELETE CASCADE
);


-- TABLE 20: Vehicle
CREATE TABLE Vehicle (
V_ID VARCHAR2(20) PRIMARY KEY,
Name VARCHAR2(100) NOT NULL,
Type VARCHAR2(50),
Base_ID VARCHAR2(20),
Status VARCHAR2(20) DEFAULT 'AVAILABLE',
Capacity NUMBER,
Range_km NUMBER,
V_Serial_No VARCHAR2(50) UNIQUE,
CONSTRAINT fk_vehicle_base FOREIGN KEY (Base_ID) REFERENCES Base(Base_ID) ON DELETE CASCADE,
CONSTRAINT chk_vehicle_status CHECK (Status IN ('AVAILABLE', 'IN_USE', 'MAINTENANCE', 'DECOMMISSIONED')),
CONSTRAINT chk_capacity CHECK (Capacity > 0),
CONSTRAINT chk_range CHECK (Range_km >= 0)
);


-- TABLE 21: Inventory
CREATE TABLE Inventory (
Inventory_ID VARCHAR2(20) PRIMARY KEY,
Base_ID VARCHAR2(20) NOT NULL,
Category VARCHAR2(50) NOT NULL,
Last_Audit_Date DATE,
Next_Audit_Date DATE,
CONSTRAINT fk_inventory_base FOREIGN KEY (Base_ID) REFERENCES Base(Base_ID) ON DELETE CASCADE,
CONSTRAINT chk_audit_dates CHECK (Next_Audit_Date IS NULL OR Next_Audit_Date > Last_Audit_Date)
);


-- TABLE 22: Supply_Item
CREATE TABLE Supply_Item (
SupplyItem_ID VARCHAR2(20) PRIMARY KEY,
Name VARCHAR2(100) NOT NULL,
Quantity NUMBER DEFAULT 0,
Inventory_ID VARCHAR2(20) NOT NULL,
Category VARCHAR2(50),
CONSTRAINT fk_supply_inventory FOREIGN KEY (Inventory_ID) REFERENCES Inventory(Inventory_ID) ON DELETE CASCADE,
CONSTRAINT chk_quantity CHECK (Quantity >= 0)
);


-- TABLE 23: Medical_Supply
CREATE TABLE Medical_Supply (
SupplyItem_ID VARCHAR2(20) PRIMARY KEY,
Type VARCHAR2(50),
EX_Date DATE,
Storage_Reg VARCHAR2(100),
Missions_used NUMBER DEFAULT 0,
Critical_Level VARCHAR2(20),
CONSTRAINT fk_medical_supply FOREIGN KEY (SupplyItem_ID) REFERENCES Supply_Item(SupplyItem_ID) ON DELETE CASCADE,
CONSTRAINT chk_critical_level CHECK (Critical_Level IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
CONSTRAINT chk_medical_missions CHECK (Missions_used >= 0)
);


-- TABLE 24: Vehicle_Supply
CREATE TABLE Vehicle_Supply (
SupplyItem_ID VARCHAR2(20) PRIMARY KEY,
Type VARCHAR2(50),
Fuel_Type VARCHAR2(30),
Oil_Type VARCHAR2(30),
Battery_Cap VARCHAR2(50),
Tire_Type VARCHAR2(50),
CONSTRAINT fk_vehicle_supply FOREIGN KEY (SupplyItem_ID) REFERENCES Supply_Item(SupplyItem_ID) ON DELETE CASCADE
);


-- TABLE 25: Weapon_Supply
CREATE TABLE Weapon_Supply (
SupplyItem_ID VARCHAR2(20) PRIMARY KEY,
Type VARCHAR2(50),
Caliber VARCHAR2(30),
Range_meters VARCHAR2(50),
Oper_Status VARCHAR2(20) DEFAULT 'OPERATIONAL',
Missions_used NUMBER DEFAULT 0,
CONSTRAINT fk_weapon_supply FOREIGN KEY (SupplyItem_ID) REFERENCES Supply_Item(SupplyItem_ID) ON DELETE CASCADE,
CONSTRAINT chk_oper_status CHECK (Oper_Status IN ('OPERATIONAL', 'MAINTENANCE', 'DAMAGED', 'DECOMMISSIONED')),
CONSTRAINT chk_weapon_missions CHECK (Missions_used >= 0)
);


-- TABLE 26: Mission_Supply
CREATE TABLE Mission_Supply (
SupplyItem_ID VARCHAR2(20),
Mission_ID NUMBER,
Quantity_Used NUMBER DEFAULT 1,
Assignment_Date DATE DEFAULT SYSDATE,
PRIMARY KEY (SupplyItem_ID, Mission_ID),
CONSTRAINT fk_ms_supply FOREIGN KEY (SupplyItem_ID) REFERENCES Supply_Item(SupplyItem_ID) ON DELETE CASCADE,
CONSTRAINT fk_ms_mission FOREIGN KEY (Mission_ID) REFERENCES Mission(Mission_ID) ON DELETE CASCADE,
CONSTRAINT chk_qty_used CHECK (Quantity_Used > 0)
);


-- TABLE 27: Nuclear_Arsenal
CREATE TABLE Nuclear_Arsenal (
Nuclear_ID VARCHAR2(20) PRIMARY KEY,
Country_ID VARCHAR2(10),
Commander_ID VARCHAR2(20),
Base_ID VARCHAR2(20),
Type VARCHAR2(50),
Quantity NUMBER,
Auth_By_Elder_ID VARCHAR2(10),
CONSTRAINT fk_nuclear_country FOREIGN KEY (Country_ID) REFERENCES Country(Country_ID) ON DELETE CASCADE,
CONSTRAINT fk_nuclear_commander FOREIGN KEY (Commander_ID) REFERENCES Personnel(Personnel_ID) ON DELETE SET NULL,
CONSTRAINT fk_nuclear_base FOREIGN KEY (Base_ID) REFERENCES Base(Base_ID) ON DELETE CASCADE,
CONSTRAINT fk_nuclear_elder FOREIGN KEY (Auth_By_Elder_ID) REFERENCES FiveElder(Elder_ID) ON DELETE SET NULL,
CONSTRAINT chk_nuclear_quantity CHECK (Quantity >= 0)
);


-- TABLE 28: MissionVehicle
CREATE TABLE MissionVehicle (
Mission_ID NUMBER,
V_ID VARCHAR2(20),
Role VARCHAR2(50),
Driver_ID VARCHAR2(20),
Assignment_Date DATE DEFAULT SYSDATE,
Status VARCHAR2(20) DEFAULT 'ASSIGNED',
PRIMARY KEY (Mission_ID, V_ID),
CONSTRAINT fk_mv_mission FOREIGN KEY (Mission_ID) REFERENCES Mission(Mission_ID) ON DELETE CASCADE,
CONSTRAINT fk_mv_vehicle FOREIGN KEY (V_ID) REFERENCES Vehicle(V_ID) ON DELETE CASCADE,
CONSTRAINT fk_mv_driver FOREIGN KEY (Driver_ID) REFERENCES Personnel(Personnel_ID) ON DELETE SET NULL,
CONSTRAINT chk_mv_role CHECK (Role IN ('TRANSPORT', 'COMBAT', 'SUPPORT', 'RECON', 'MEDEVAC', 'LOGISTICS')),
CONSTRAINT chk_mv_status CHECK (Status IN ('ASSIGNED', 'IN_USE', 'RETURNED', 'DAMAGED'))
);


-- TABLE 29: Incident_Report
CREATE TABLE Incident_Report (
Incident_ID VARCHAR2(20) PRIMARY KEY,
Base_ID VARCHAR2(20) NOT NULL,
Personnel_ID VARCHAR2(20),
Description VARCHAR2(1000) NOT NULL,
Incident_Date DATE NOT NULL,
Reported_Date DATE DEFAULT SYSDATE,
Reported_By VARCHAR2(100) NOT NULL,
Status VARCHAR2(20) DEFAULT 'OPEN',
Resolution_Notes VARCHAR2(500),
CONSTRAINT fk_incident_base FOREIGN KEY (Base_ID) REFERENCES Base(Base_ID) ON DELETE CASCADE,
CONSTRAINT fk_incident_personnel FOREIGN KEY (Personnel_ID) REFERENCES Personnel(Personnel_ID) ON DELETE SET NULL,
CONSTRAINT chk_incident_status CHECK (Status IN ('OPEN', 'UNDER_REVIEW', 'RESOLVED', 'CLOSED')),
CONSTRAINT chk_inc_dates CHECK (Reported_Date >= Incident_Date)
);



UPDATE Base b
SET No_of_Personnel = 
(
SELECT COUNT(*)
FROM Personnel p
WHERE p.Base_ID = b.Base_ID
);

UPDATE Country c
SET No_of_Bases = 
(
SELECT COUNT(*)
FROM Base b
WHERE b.Country_ID = c.Country_ID
);


