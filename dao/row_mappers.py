from entity.customer import Customer
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.rider import Rider
from entity.order import Order
from entity.order_item import OrderItem
CUSTOMER_SELECT = "SELECT CustomerID, FirstName, LastName, Phone, Address FROM Customer"
RESTAURANT_SELECT = "SELECT RestaurantID, Name, Cuisine, City, CapacityPerHour FROM Restaurant"
MENU_ITEM_SELECT = "SELECT ItemID, RestaurantID, ItemName, Price FROM MenuItem"
RIDER_SELECT = "SELECT RiderID, FirstName, LastName, VehicleType, Status FROM Rider"
ORDER_SELECT = ("SELECT o.OrderID, o.CustomerID, c.FirstName, c.LastName, c.Phone, o.RestaurantID, r.Name, r.CapacityPerHour, "
                "o.RiderID, o.OrderDate, o.Status, o.TotalAmount, rd.FirstName, rd.LastName, rd.VehicleType, rd.Status "
                "FROM [Order] o JOIN Customer c ON c.CustomerID = o.CustomerID JOIN Restaurant r ON r.RestaurantID = o.RestaurantID "
                "LEFT JOIN Rider rd ON rd.RiderID = o.RiderID")
ORDER_ITEM_SELECT = ("SELECT oi.OrderItemID, oi.OrderID, oi.ItemID, oi.Quantity, m.RestaurantID, m.ItemName, m.Price "
                     "FROM OrderItem oi JOIN MenuItem m ON m.ItemID = oi.ItemID")
ACTIVE_QUEUE_SQL = "SELECT COUNT(*) FROM [Order] WHERE RestaurantID = ? AND Status IN ('Placed', 'Confirmed', 'Assigned')"
def build_customer(row):
    return Customer(row[0], row[1], row[2], row[3], row[4])
def build_restaurant(row):
    return Restaurant(row[0], row[1], row[2], row[3], row[4])
def build_menu_item(row):
    return MenuItem(row[0], row[2], float(row[3]), row[1])
def build_rider(row):
    return Rider(row[0], row[1], row[2], None, row[3], row[4])
def build_order(row):
    customer = Customer(row[1], row[2], row[3], row[4])
    restaurant = Restaurant(row[5], row[6], "", "", row[7])
    rider = Rider(row[8], row[12], row[13], None, row[14], row[15]) if row[8] is not None else None
    return Order(row[0], customer, restaurant, None, rider, row[10], row[9], float(row[11]))
def build_order_item(row):
    return OrderItem(row[0], MenuItem(row[2], row[5], float(row[6]), row[4]), row[3], row[1])
