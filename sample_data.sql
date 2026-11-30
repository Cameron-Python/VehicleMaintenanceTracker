-- Optional example data. Run once on a fresh database after schema.sql.
USE VehicleMaintenanceTracker;
INSERT INTO `User` (FirstName, LastName, Email) VALUES ('Alex', 'Taylor', 'alex@example.com');
SET @owner = LAST_INSERT_ID();
INSERT INTO Vehicle (UserID, Make, Model, `Year`, VIN, CurrentMileage)
VALUES (@owner, 'Toyota', 'Corolla', 2018, NULL, 65000);
SET @vehicle = LAST_INSERT_ID();
INSERT INTO ServiceType (ServiceName, Description) VALUES ('Oil change', 'Change oil and filter');
SET @service = LAST_INSERT_ID();
INSERT INTO ServiceType (ServiceName, Description) VALUES ('Tire rotation', 'Rotate tires');
INSERT INTO ServiceLocation (LocationName, Address, PhoneNumber)
VALUES ('Example Auto Shop', '123 Main Street', '555-0100');
SET @location = LAST_INSERT_ID();
INSERT INTO MaintenanceRecord (VehicleID, ServiceTypeID, LocationID, ServiceDate, Mileage, Cost, Notes)
VALUES (@vehicle, @service, @location, '2026-06-01', 62000, 49.99, 'Oil and filter');
INSERT INTO MaintenanceSchedule (VehicleID, ServiceTypeID, DueDate, DueMileage, Status)
VALUES (@vehicle, @service, '2027-06-01', 67000, 'Pending');
