import unittest
from datetime import datetime, timedelta
from dao.report_generator import ReportGenerator
from entity.customer import Customer
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from entity.restaurant import Restaurant
from entity.rider import Rider
class TestReports(unittest.TestCase):
    def setUp(self):
        self.rg = ReportGenerator()
        self.now = datetime(2026, 12, 11, 12, 0)
        self.dhoni = Customer(1, "Mahendra", "Dhoni", "9", "x")
        self.kohli = Customer(2, "Virat", "Kohli", "9", "x")
        self.eden = Restaurant(1, "Eden Tandoor", "", "", 10)
        self.wok = Restaurant(2, "Wankhede Wok", "", "", 10)
        self.empty = Restaurant(3, "Quiet Cafe", "", "", 10)
    def order(self, oid, customer, restaurant, total, minutes=None, status="Placed"):
        o = Order(oid, customer, restaurant, None, None, status, self.now - timedelta(minutes=60), total)
        if minutes is not None:
            o.status = "Delivered"
            o.delivered_at = o.order_date + timedelta(minutes=minutes)
        return o
    def test_tc08_idle_riders_only_qualifying(self):
        riders = [Rider(1, "A", "A", None, "Bike", "Available"), Rider(2, "B", "B", None, "Bike", "Available"), Rider(3, "C", "C", None, "Bike", "Busy"), Rider(4, "D", "D", None, "Bike", "Available")]
        riders[0].available_since = self.now - timedelta(minutes=45)
        riders[1].available_since = self.now - timedelta(minutes=10)
        riders[2].available_since = self.now - timedelta(minutes=90)
        riders[3].available_since = self.now - timedelta(minutes=30)
        self.assertEqual([r.rider_id for r in self.rg.get_idle_riders(riders, 30, self.now)], [1])
    def test_tc08_idle_riders_empty(self):
        self.assertEqual(self.rg.get_idle_riders([], 30, self.now), [])
    def test_tc08_frequent_customers(self):
        orders = [self.order(1, self.dhoni, self.eden, 10), self.order(2, self.dhoni, self.eden, 10), self.order(3, self.dhoni, self.wok, 10), self.order(4, self.kohli, self.wok, 10)]
        self.assertEqual(self.rg.get_frequent_customers(orders, 2), [("Mahendra Dhoni", 3)])
        self.assertEqual(self.rg.get_frequent_customers(orders, 3), [])
    def test_tc08_frequent_customers_empty(self):
        self.assertEqual(self.rg.get_frequent_customers([], 1), [])
    def test_tc09_top_selling_items(self):
        biryani, raita = MenuItem(1, "Chicken Biryani", 220), MenuItem(2, "Raita", 40)
        items = [OrderItem(1, biryani, 2), OrderItem(2, raita, 5), OrderItem(3, biryani, 4)]
        self.assertEqual(self.rg.get_top_selling_items(items, 1), [("Chicken Biryani", 6)])
        self.assertEqual(self.rg.get_top_selling_items(items, 5), [("Chicken Biryani", 6), ("Raita", 5)])
    def test_top_n_boundaries(self):
        items = [OrderItem(1, MenuItem(1, "Raita", 40), 2)]
        for n, expected in [(0, 0), (-3, 0), (1, 1), (10, 1)]:
            with self.subTest(n=n):
                self.assertEqual(len(self.rg.get_top_selling_items(items, n)), expected)
    def test_tc09_top_selling_empty(self):
        self.assertEqual(self.rg.get_top_selling_items([], 3), [])
    def test_tc09_revenue_by_restaurant(self):
        orders = [self.order(1, self.dhoni, self.eden, 100.5), self.order(2, self.kohli, self.eden, 50), self.order(3, self.kohli, self.wok, 20)]
        self.assertEqual(self.rg.get_revenue_by_restaurant(orders), {"Eden Tandoor": 150.5, "Wankhede Wok": 20})
        self.assertEqual(self.rg.get_revenue_by_restaurant([]), {})
    def test_tc09_average_delivery_without_divide_by_zero(self):
        orders = [self.order(1, self.dhoni, self.eden, 10, 30), self.order(2, self.kohli, self.eden, 10, 50), self.order(3, self.kohli, self.wok, 10), self.order(4, self.kohli, self.empty, 10)]
        result = self.rg.get_average_delivery_time_by_restaurant(orders)
        self.assertEqual(result, {"Eden Tandoor": 40.0, "Wankhede Wok": 0.0, "Quiet Cafe": 0.0})
        self.assertEqual(self.rg.get_average_delivery_time_by_restaurant([]), {})
    def test_busiest_restaurants(self):
        orders = [self.order(1, self.dhoni, self.wok, 1), self.order(2, self.dhoni, self.wok, 1), self.order(3, self.dhoni, self.eden, 1)]
        self.assertEqual(self.rg.get_busiest_restaurants(orders, 1), [("Wankhede Wok", 2)])
        self.assertEqual(self.rg.get_busiest_restaurants([], 3), [])
if __name__ == "__main__":
    unittest.main()
