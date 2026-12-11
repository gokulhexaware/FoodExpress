from datetime import datetime, timedelta
from unittest.mock import MagicMock
from dao.database_context import DatabaseContext
from dao.i_customer_service import ICustomerService
from dao.i_restaurant_service import IRestaurantService
from dao.i_menu_item_service import IMenuItemService
from dao.i_rider_service import IRiderService
from dao.order_service import OrderService
from entity.customer import Customer
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.rider import Rider
from entity.order import Order
from entity.order_item import OrderItem
def make_customer(i=1, first="Mahendra", last="Dhoni"):
    return Customer(i, first, last, "9840010000", "Marina Road")
def make_restaurant(i=1, name="Chepauk Biryani House", capacity=20):
    return Restaurant(i, name, "Biryani", "Chennai", capacity)
def make_order(customer=None, restaurant=None, qty=2, price=220.0, status="Placed", order_date=None):
    item = MenuItem(1, "Chicken Biryani", price, 1)
    order = Order(1, customer or make_customer(), restaurant or make_restaurant(), [OrderItem(1, item, qty)], None, status, order_date)
    order.calculate_total()
    return order
def make_service(restaurant=None, at_capacity=False, items=None, customer=True):
    conn = MagicMock()
    cursor = conn.cursor.return_value
    cursor.fetchone.return_value = (55,)
    cursor.rowcount = 1
    customers = MagicMock(spec=ICustomerService)
    customers.get_customer_by_id.return_value = make_customer() if customer else None
    restaurants = MagicMock(spec=IRestaurantService)
    restaurants.get_restaurant_by_id.return_value = restaurant or make_restaurant()
    restaurants.is_at_capacity.return_value = at_capacity
    menu = MagicMock(spec=IMenuItemService)
    catalog = items if items is not None else {1: MenuItem(1, "Chicken Biryani", 220, 1), 2: MenuItem(2, "Raita", 40, 1), 3: MenuItem(3, "Veg Noodles", 150, 2)}
    menu.get_menu_item_by_id.side_effect = lambda i: catalog.get(i)
    riders = MagicMock(spec=IRiderService)
    service = OrderService(customers, restaurants, menu, riders, None, DatabaseContext(conn))
    return service, conn, cursor, riders
