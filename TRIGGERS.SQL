
-- Trigger: Update Base.No_of_Personnel when Personnel is inserted
CREATE OR REPLACE TRIGGER base_personnel_insert
AFTER INSERT ON Personnel
FOR EACH ROW
BEGIN
UPDATE Base 
SET No_of_Personnel = NVL(No_of_Personnel, 0) + 1 
WHERE Base_ID = :NEW.Base_ID;
END;

-- Trigger: Update Base.No_of_Personnel when Personnel is deleted
CREATE OR REPLACE TRIGGER base_personnel_delete
AFTER DELETE ON Personnel
FOR EACH ROW
BEGIN
UPDATE Base 
SET No_of_Personnel = NVL(No_of_Personnel, 0) - 1 
WHERE Base_ID = :OLD.Base_ID;
END;


-- Trigger: Update Country.No_of_Bases when Base is inserted
CREATE OR REPLACE TRIGGER country_base_insert
AFTER INSERT ON Base
FOR EACH ROW
BEGIN
UPDATE Country 
SET No_of_Bases = NVL(No_of_Bases, 0) + 1 
WHERE Country_ID = :NEW.Country_ID;
END;


-- Trigger: Update Country.No_of_Bases when Base is deleted
CREATE OR REPLACE TRIGGER country_base_delete
AFTER DELETE ON Base
FOR EACH ROW
BEGIN
UPDATE Country 
SET No_of_Bases = NVL(No_of_Bases, 0) - 1 
WHERE Country_ID = :OLD.Country_ID;
END;


-- Trigger: Update Supply_Item Quantity when used in Mission_Supply
CREATE OR REPLACE TRIGGER supply_quantity_update
AFTER INSERT OR UPDATE OF Quantity_Used OR DELETE ON Mission_Supply
FOR EACH ROW
BEGIN
IF INSERTING THEN
UPDATE Supply_Item 
SET Quantity = GREATEST(Quantity - :NEW.Quantity_Used, 0) 
WHERE SupplyItem_ID = :NEW.SupplyItem_ID;
ELSIF UPDATING THEN
UPDATE Supply_Item 
SET Quantity = Quantity + :OLD.Quantity_Used - :NEW.Quantity_Used 
WHERE SupplyItem_ID = :NEW.SupplyItem_ID;
ELSIF DELETING THEN
UPDATE Supply_Item 
SET Quantity = Quantity + :OLD.Quantity_Used 
WHERE SupplyItem_ID = :OLD.SupplyItem_ID;
END IF;
END;


-- Trigger: Validate Personnel Age before insertion
CREATE OR REPLACE TRIGGER validate_personnel_age
BEFORE INSERT OR UPDATE OF Date_of_Birth ON Personnel
FOR EACH ROW
DECLARE
v_age NUMBER;
BEGIN
IF :NEW.Date_of_Birth IS NOT NULL THEN
v_age := FLOOR(MONTHS_BETWEEN(SYSDATE, :NEW.Date_of_Birth) / 12);
IF v_age < 18 THEN
RAISE_APPLICATION_ERROR(-20001, 'Personnel must be at least 18 years old');
ELSIF v_age > 65 THEN
RAISE_APPLICATION_ERROR(-20002, 'Personnel age cannot exceed 65 years');
END IF;
END IF;
END;





