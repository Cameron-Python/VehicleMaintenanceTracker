CREATE DATABASE IF NOT EXISTS VehicleMaintenanceTracker;
USE VehicleMaintenanceTracker;

CREATE TABLE IF NOT EXISTS `User` (
    UserID INT AUTO_INCREMENT PRIMARY KEY,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Vehicle (
    VehicleID INT AUTO_INCREMENT PRIMARY KEY,
    UserID INT NOT NULL,
    Make VARCHAR(50) NOT NULL,
    Model VARCHAR(50) NOT NULL,
    `Year` INT NOT NULL,
    VIN VARCHAR(17) UNIQUE,
    CurrentMileage INT NOT NULL DEFAULT 0,
    FOREIGN KEY (UserID) REFERENCES `User`(UserID)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ServiceType (
    ServiceTypeID INT AUTO_INCREMENT PRIMARY KEY,
    ServiceName VARCHAR(100) NOT NULL,
    Description VARCHAR(255)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS ServiceLocation (
    LocationID INT AUTO_INCREMENT PRIMARY KEY,
    LocationName VARCHAR(100) NOT NULL,
    Address VARCHAR(255),
    PhoneNumber VARCHAR(30)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS MaintenanceRecord (
    RecordID INT AUTO_INCREMENT PRIMARY KEY,
    VehicleID INT NOT NULL,
    ServiceTypeID INT NOT NULL,
    LocationID INT NOT NULL,
    ServiceDate DATE NOT NULL,
    Mileage INT NOT NULL,
    Cost DECIMAL(10,2) NOT NULL,
    Notes TEXT,
    FOREIGN KEY (VehicleID) REFERENCES Vehicle(VehicleID),
    FOREIGN KEY (ServiceTypeID) REFERENCES ServiceType(ServiceTypeID),
    FOREIGN KEY (LocationID) REFERENCES ServiceLocation(LocationID)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS MaintenanceSchedule (
    ScheduleID INT AUTO_INCREMENT PRIMARY KEY,
    VehicleID INT NOT NULL,
    ServiceTypeID INT NOT NULL,
    DueDate DATE,
    DueMileage INT,
    Status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    CONSTRAINT chk_schedule_due CHECK (DueDate IS NOT NULL OR DueMileage IS NOT NULL),
    FOREIGN KEY (VehicleID) REFERENCES Vehicle(VehicleID),
    FOREIGN KEY (ServiceTypeID) REFERENCES ServiceType(ServiceTypeID)
) ENGINE=InnoDB;
