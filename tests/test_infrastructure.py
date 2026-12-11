import os
import tempfile
import unittest
from unittest.mock import MagicMock
import pyodbc
from dao.database_context import DatabaseContext
from dao.memory_services import build_memory_services
from exception.food_express_errors import DataAccessError, OrderNotFoundError, FoodExpressError
from main import concurrency_demo
from util.property_util import PropertyUtil
class TestPropertyUtil(unittest.TestCase):
    def setUp(self):
        self.old = PropertyUtil.file_path
        fd, self.path = tempfile.mkstemp(suffix=".properties")
        os.close(fd)
        PropertyUtil.file_path = self.path
    def tearDown(self):
        PropertyUtil.file_path = self.old
        os.remove(self.path)
    def write(self, text):
        with open(self.path, "w") as f:
            f.write(text)
    def test_windows_authentication_string(self):
        self.write("hostname=localhost\\SQLEXPRESS\ndbname=FoodExpressDB\nusername=\npassword=\nport=\ndriver=ODBC Driver 17 for SQL Server\n")
        text = PropertyUtil.get_property_string()
        self.assertIn("DRIVER={ODBC Driver 17 for SQL Server}", text)
        self.assertIn("SERVER=localhost\\SQLEXPRESS;", text)
        self.assertIn("DATABASE=FoodExpressDB;", text)
        self.assertIn("Trusted_Connection=yes", text)
        self.assertNotIn("PWD", text)
    def test_sql_login_and_port(self):
        self.write("hostname=dbhost\ndbname=Test\nusername=gokul\npassword=secret\nport=1433\ndriver=X\n")
        text = PropertyUtil.get_property_string()
        self.assertIn("SERVER=dbhost,1433;", text)
        self.assertIn("UID=gokul;PWD=secret;", text)
        self.assertNotIn("Trusted_Connection", text)
    def test_missing_file_raises(self):
        PropertyUtil.file_path = self.path + ".missing"
        with self.assertRaises(FileNotFoundError):
            PropertyUtil.get_property_string()
    def test_get_int_with_default_and_bad_value(self):
        self.write("idle_minutes=abc\nmax_delivery_minutes=45\n")
        self.assertEqual(PropertyUtil.get_int("idle_minutes", 30), 30)
        self.assertEqual(PropertyUtil.get_int("max_delivery_minutes", 60), 45)
        self.assertEqual(PropertyUtil.get_int("not_there", 7), 7)
class TestDatabaseContext(unittest.TestCase):
    def setUp(self):
        self.conn = MagicMock()
        self.cursor = self.conn.cursor.return_value
        self.ctx = DatabaseContext(self.conn)
    def test_parameters_are_passed_separately_from_sql(self):
        self.ctx.fetch_all("SELECT * FROM Customer WHERE CustomerID = ?", (1,))
        self.cursor.execute.assert_called_once_with("SELECT * FROM Customer WHERE CustomerID = ?", (1,))
        self.cursor.close.assert_called_once()
    def test_transaction_commits_on_success(self):
        self.assertEqual(self.ctx.run_in_transaction(lambda c: 5), 5)
        self.conn.commit.assert_called_once()
    def test_transaction_rolls_back_on_error(self):
        def work(c):
            raise ValueError("bad")
        with self.assertRaises(ValueError):
            self.ctx.run_in_transaction(work)
        self.conn.rollback.assert_called_once()
        self.conn.commit.assert_not_called()
    def test_sql_error_becomes_data_access_error_with_cause(self):
        self.cursor.execute.side_effect = pyodbc.Error("fail")
        with self.assertRaises(DataAccessError) as cm:
            self.ctx.execute("DELETE FROM Customer WHERE CustomerID = ?", (1,))
        self.assertIsInstance(cm.exception.__cause__, pyodbc.Error)
    def test_fetch_one_returns_none_for_no_rows(self):
        self.cursor.fetchall.return_value = []
        self.assertIsNone(self.ctx.fetch_one("SELECT 1 WHERE 1 = 0"))
    def test_all_custom_errors_share_one_base(self):
        self.assertTrue(issubclass(OrderNotFoundError, FoodExpressError))
class TestMemoryServicesAndConcurrency(unittest.TestCase):
    def setUp(self):
        self.s = build_memory_services()
        self.s["customer"].add_customer({"first_name": "Virat", "last_name": "Kohli", "phone": "9", "address": "x"})
        self.s["restaurant"].add_restaurant({"name": "Eden Tandoor", "cuisine": "N", "city": "K", "capacity_per_hour": 5})
        self.s["menu_item"].add_menu_item({"item_name": "Naan", "price": 45, "restaurant_id": 1})
        for i, st in enumerate(["Available", "Available", "Busy"]):
            self.s["rider"].add_rider({"first_name": "R", "last_name": str(i), "vehicle_type": "Bike", "status": st})
    def test_all_30_crud_methods_exist_on_memory_services(self):
        names = {"customer": "customer", "restaurant": "restaurant", "menu_item": "menu_item", "rider": "rider", "order": "order", "order_item": "order_item"}
        count = 0
        for key, name in names.items():
            plural = {"customer": "customers", "restaurant": "restaurants", "menu_item": "menu_items", "rider": "riders", "order": "orders", "order_item": "order_items"}[key]
            for m in (f"get_{name}_by_id", f"get_all_{plural}", f"add_{name}", f"update_{name}", f"delete_{name}"):
                self.assertTrue(callable(getattr(self.s[key], m)), m)
                count += 1
        self.assertEqual(count, 30)
    def test_memory_place_order_and_deliver_frees_rider(self):
        order = self.s["order"].place_order(1, 1, [(1, 2)])
        self.s["order"].assign_rider(order.order_id, 1)
        self.assertEqual(self.s["rider"].get_rider_by_id(1).status, "Busy")
        self.s["order"].mark_delivered(order.order_id)
        self.assertEqual(self.s["rider"].get_rider_by_id(1).status, "Available")
    def test_rider_matching_picks_nearest_available(self):
        order = self.s["order"].place_order(1, 1, [(1, 1)])
        out = concurrency_demo.parallel_rider_matching(order, self.s["rider"].get_all_riders(), 0)
        self.assertEqual(len(out["results"]), 2)
        self.assertEqual(out["best"][1], min(r[1] for r in out["results"]))
    def test_rider_matching_with_no_available_riders(self):
        order = self.s["order"].place_order(1, 1, [(1, 1)])
        self.assertIsNone(concurrency_demo.parallel_rider_matching(order, [], 0)["best"])
    def test_fan_out_reports_failures_without_crashing(self):
        out = concurrency_demo.multi_restaurant_fan_out(self.s["order"], 1, [(1, 1, 1), (1, 99, 1)], 0)
        self.assertEqual(out["confirmed"], 0)
        out = concurrency_demo.multi_restaurant_fan_out(self.s["order"], 1, [(1, 1, 1)], 0)
        self.assertEqual(out["confirmed"], 1)
    def test_eta_and_dashboard(self):
        self.s["order"].place_order(1, 1, [(1, 1)])
        orders = self.s["order"].get_all_orders()
        rounds = concurrency_demo.recalculate_etas(orders, {}, 2, 0, 0)
        self.assertEqual(len(rounds), 2)
        self.assertEqual(len(rounds[0]), 1)
        data = concurrency_demo.dashboard_load(1, orders, self.s["rider"].get_all_riders(), 0)
        self.assertEqual(data["queue"], 1)
if __name__ == "__main__":
    unittest.main()
