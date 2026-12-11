IF DB_ID('FoodExpressDB') IS NULL CREATE DATABASE FoodExpressDB;
GO
USE FoodExpressDB;
GO
IF OBJECT_ID('OrderItem','U') IS NOT NULL DROP TABLE OrderItem;
IF OBJECT_ID('[Order]','U') IS NOT NULL DROP TABLE [Order];
IF OBJECT_ID('MenuItem','U') IS NOT NULL DROP TABLE MenuItem;
IF OBJECT_ID('Rider','U') IS NOT NULL DROP TABLE Rider;
IF OBJECT_ID('Restaurant','U') IS NOT NULL DROP TABLE Restaurant;
IF OBJECT_ID('Customer','U') IS NOT NULL DROP TABLE Customer;
GO
CREATE TABLE Customer (
    CustomerID INT IDENTITY(1,1) CONSTRAINT PK_Customer PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    Phone NVARCHAR(20) NOT NULL,
    Address NVARCHAR(200) NOT NULL
);
CREATE TABLE Restaurant (
    RestaurantID INT IDENTITY(1,1) CONSTRAINT PK_Restaurant PRIMARY KEY,
    Name NVARCHAR(100) NOT NULL,
    Cuisine NVARCHAR(50) NOT NULL,
    City NVARCHAR(50) NOT NULL,
    CapacityPerHour INT NOT NULL CONSTRAINT CK_Restaurant_Capacity CHECK (CapacityPerHour >= 0)
);
CREATE TABLE MenuItem (
    ItemID INT IDENTITY(1,1) CONSTRAINT PK_MenuItem PRIMARY KEY,
    RestaurantID INT NOT NULL CONSTRAINT FK_MenuItem_Restaurant REFERENCES Restaurant(RestaurantID),
    ItemName NVARCHAR(100) NOT NULL,
    Price DECIMAL(10,2) NOT NULL CONSTRAINT CK_MenuItem_Price CHECK (Price >= 0)
);
CREATE TABLE Rider (
    RiderID INT IDENTITY(1,1) CONSTRAINT PK_Rider PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    VehicleType NVARCHAR(20) NOT NULL,
    Status NVARCHAR(20) NOT NULL CONSTRAINT DF_Rider_Status DEFAULT 'Offline'
        CONSTRAINT CK_Rider_Status CHECK (Status IN ('Available','Busy','Offline'))
);
CREATE TABLE [Order] (
    OrderID INT IDENTITY(1,1) CONSTRAINT PK_Order PRIMARY KEY,
    CustomerID INT NOT NULL CONSTRAINT FK_Order_Customer REFERENCES Customer(CustomerID),
    RestaurantID INT NOT NULL CONSTRAINT FK_Order_Restaurant REFERENCES Restaurant(RestaurantID),
    RiderID INT NULL CONSTRAINT FK_Order_Rider REFERENCES Rider(RiderID),
    OrderDate DATETIME2 NOT NULL CONSTRAINT DF_Order_OrderDate DEFAULT SYSDATETIME(),
    Status NVARCHAR(20) NOT NULL CONSTRAINT DF_Order_Status DEFAULT 'Placed'
        CONSTRAINT CK_Order_Status CHECK (Status IN ('Placed','PendingPayment','Confirmed','Assigned','Delivered','Cancelled')),
    TotalAmount DECIMAL(10,2) NOT NULL CONSTRAINT DF_Order_Total DEFAULT 0 CONSTRAINT CK_Order_Total CHECK (TotalAmount >= 0)
);
CREATE TABLE OrderItem (
    OrderItemID INT IDENTITY(1,1) CONSTRAINT PK_OrderItem PRIMARY KEY,
    OrderID INT NOT NULL CONSTRAINT FK_OrderItem_Order REFERENCES [Order](OrderID),
    ItemID INT NOT NULL CONSTRAINT FK_OrderItem_MenuItem REFERENCES MenuItem(ItemID),
    Quantity INT NOT NULL CONSTRAINT CK_OrderItem_Quantity CHECK (Quantity > 0)
);
GO
