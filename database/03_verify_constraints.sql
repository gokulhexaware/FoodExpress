USE FoodExpressDB;
GO
SET NOCOUNT ON;
DECLARE @Result TABLE (TestNo INT, Test NVARCHAR(100), Expected NVARCHAR(20), Actual NVARCHAR(20));

BEGIN TRAN;
BEGIN TRY
    SET IDENTITY_INSERT Customer ON; INSERT INTO Customer (CustomerID,FirstName,LastName,Phone,Address) VALUES (1,'Dup','Key','1','x'); SET IDENTITY_INSERT Customer OFF;
    INSERT INTO @Result VALUES (1, 'Primary key: duplicate CustomerID', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (1, 'Primary key: duplicate CustomerID', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;
SET IDENTITY_INSERT Customer OFF;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO Customer (FirstName,LastName,Phone,Address) VALUES ('Test','Customer','9000000000','Chennai');
    INSERT INTO @Result VALUES (2, 'Customer: valid row', 'ACCEPTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (2, 'Customer: valid row', 'ACCEPTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO Customer (FirstName,LastName,Phone,Address) VALUES ('Test','Customer',NULL,'Chennai');
    INSERT INTO @Result VALUES (3, 'Customer: NULL Phone', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (3, 'Customer: NULL Phone', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO Restaurant (Name,Cuisine,City,CapacityPerHour) VALUES ('Test','Test','Chennai',0);
    INSERT INTO @Result VALUES (4, 'Restaurant: valid CapacityPerHour 0 (boundary)', 'ACCEPTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (4, 'Restaurant: valid CapacityPerHour 0 (boundary)', 'ACCEPTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO Restaurant (Name,Cuisine,City,CapacityPerHour) VALUES ('Test','Test','Chennai',-1);
    INSERT INTO @Result VALUES (5, 'Restaurant: CapacityPerHour -1', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (5, 'Restaurant: CapacityPerHour -1', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO MenuItem (RestaurantID,ItemName,Price) VALUES (1,'Free Sample',0);
    INSERT INTO @Result VALUES (6, 'MenuItem: valid Price 0 (boundary)', 'ACCEPTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (6, 'MenuItem: valid Price 0 (boundary)', 'ACCEPTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO MenuItem (RestaurantID,ItemName,Price) VALUES (1,'Bad Price',-5);
    INSERT INTO @Result VALUES (7, 'MenuItem: negative Price', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (7, 'MenuItem: negative Price', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO MenuItem (RestaurantID,ItemName,Price) VALUES (2,'Test Item',50);
    INSERT INTO @Result VALUES (8, 'MenuItem: valid RestaurantID FK', 'ACCEPTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (8, 'MenuItem: valid RestaurantID FK', 'ACCEPTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO MenuItem (RestaurantID,ItemName,Price) VALUES (9999,'Test Item',50);
    INSERT INTO @Result VALUES (9, 'MenuItem: invalid RestaurantID FK', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (9, 'MenuItem: invalid RestaurantID FK', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO Rider (FirstName,LastName,VehicleType,Status) VALUES ('Test','Rider','Bike','Available');
    INSERT INTO @Result VALUES (10, 'Rider: valid Status Available', 'ACCEPTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (10, 'Rider: valid Status Available', 'ACCEPTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO Rider (FirstName,LastName,VehicleType,Status) VALUES ('Test','Rider','Bike','Flying');
    INSERT INTO @Result VALUES (11, 'Rider: invalid Status Flying', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (11, 'Rider: invalid Status Flying', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO [Order] (CustomerID,RestaurantID,RiderID,Status,TotalAmount) VALUES (1,1,NULL,'Placed',100);
    INSERT INTO @Result VALUES (12, 'Order: valid row with NULL RiderID', 'ACCEPTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (12, 'Order: valid row with NULL RiderID', 'ACCEPTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO [Order] (CustomerID,RestaurantID,Status,TotalAmount) VALUES (9999,1,'Placed',100);
    INSERT INTO @Result VALUES (13, 'Order: invalid CustomerID FK', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (13, 'Order: invalid CustomerID FK', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO [Order] (CustomerID,RestaurantID,Status,TotalAmount) VALUES (1,9999,'Placed',100);
    INSERT INTO @Result VALUES (14, 'Order: invalid RestaurantID FK', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (14, 'Order: invalid RestaurantID FK', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO [Order] (CustomerID,RestaurantID,RiderID,Status,TotalAmount) VALUES (1,1,9999,'Placed',100);
    INSERT INTO @Result VALUES (15, 'Order: invalid RiderID FK', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (15, 'Order: invalid RiderID FK', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO [Order] (CustomerID,RestaurantID,Status,TotalAmount) VALUES (1,1,'Lost',100);
    INSERT INTO @Result VALUES (16, 'Order: invalid Status Lost', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (16, 'Order: invalid Status Lost', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO OrderItem (OrderID,ItemID,Quantity) VALUES (1,1,1);
    INSERT INTO @Result VALUES (17, 'OrderItem: valid Quantity 1 (boundary)', 'ACCEPTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (17, 'OrderItem: valid Quantity 1 (boundary)', 'ACCEPTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO OrderItem (OrderID,ItemID,Quantity) VALUES (1,1,0);
    INSERT INTO @Result VALUES (18, 'OrderItem: Quantity 0', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (18, 'OrderItem: Quantity 0', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO OrderItem (OrderID,ItemID,Quantity) VALUES (99999,1,1);
    INSERT INTO @Result VALUES (19, 'OrderItem: invalid OrderID FK', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (19, 'OrderItem: invalid OrderID FK', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    INSERT INTO OrderItem (OrderID,ItemID,Quantity) VALUES (1,99999,1);
    INSERT INTO @Result VALUES (20, 'OrderItem: invalid ItemID FK', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (20, 'OrderItem: invalid ItemID FK', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
BEGIN TRY
    DELETE FROM Customer WHERE CustomerID = 1;
    INSERT INTO @Result VALUES (21, 'Delete parent: Customer 1 has orders (FK blocks)', 'REJECTED', 'ACCEPTED');
END TRY
BEGIN CATCH
    INSERT INTO @Result VALUES (21, 'Delete parent: Customer 1 has orders (FK blocks)', 'REJECTED', 'REJECTED');
END CATCH;
ROLLBACK;

BEGIN TRAN;
INSERT INTO Rider (FirstName,LastName,VehicleType) VALUES ('Default','Test','Bike');
INSERT INTO @Result SELECT 22, 'Default: Rider.Status is Offline', 'Offline', Status FROM Rider WHERE FirstName='Default';
ROLLBACK;

BEGIN TRAN;
INSERT INTO [Order] (CustomerID,RestaurantID) VALUES (1,1);
INSERT INTO @Result SELECT TOP 1 23, 'Default: Order.Status is Placed', 'Placed', Status FROM [Order] ORDER BY OrderID DESC;
ROLLBACK;

BEGIN TRAN;
INSERT INTO [Order] (CustomerID,RestaurantID) VALUES (1,1);
INSERT INTO @Result SELECT TOP 1 24, 'Default: Order.OrderDate is filled', 'Filled', CASE WHEN OrderDate IS NOT NULL THEN 'Filled' ELSE 'Null' END FROM [Order] ORDER BY OrderID DESC;
ROLLBACK;

SELECT TestNo, Test, Expected, Actual, CASE WHEN Expected = Actual THEN 'PASS' ELSE 'FAIL' END AS Result FROM @Result ORDER BY TestNo;
GO
