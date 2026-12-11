import os
import unittest
from dao.customer_service import CustomerService
from dao.restaurant_service import RestaurantService
from dao.menu_item_service import MenuItemService
from dao.rider_service import RiderService
from dao.order_service import OrderService
from dao.order_item_service import OrderItemService
from exception.food_express_errors import *
from util.db_connection import DBConnection
@unittest.skipUnless(os.environ.get("FOODEXPRESS_INTEGRATION") == "1", "set FOODEXPRESS_INTEGRATION=1 to run against SQL Server")
class TestSqlServerIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.customers = CustomerService()
        cls.restaurants = RestaurantService()
        cls.menu = MenuItemService()
        cls.riders = RiderService()
        cls.order_items = OrderItemService()
        cls.orders = OrderService(cls.customers, cls.restaurants, cls.menu, cls.riders)
    @classmethod
    def tearDownClass(cls):
        DBConnection.close_connection()
    def test_sample_data_volumes(self):
        self.assertGreaterEqual(len(self.customers.get_all_customers()), 10)
        self.assertGreaterEqual(len(self.restaurants.get_all_restaurants()), 10)
        self.assertGreaterEqual(len(self.menu.get_all_menu_items()), 10)
        self.assertGreaterEqual(len(self.riders.get_all_riders()), 10)
        self.assertGreaterEqual(len(self.orders.get_all_orders()), 200)
        self.assertGreaterEqual(len(self.order_items.get_all_order_items()), 200)
    def test_customer_crud_roundtrip(self):
        new_id = self.customers.add_customer({"first_name": "Test", "last_name": "Gill", "phone": "9000000000", "address": "Chennai"})
        try:
            self.assertEqual(self.customers.get_customer_by_id(new_id).last_name, "Gill")
            self.assertTrue(self.customers.update_customer({"customer_id": new_id, "address": "Mumbai"}))
            self.assertEqual(self.customers.get_customer_by_id(new_id).address, "Mumbai")
        finally:
            self.assertTrue(self.customers.delete_customer(new_id))
        self.assertIsNone(self.customers.get_customer_by_id(new_id))
    def test_order_not_found(self):
        with self.assertRaises(OrderNotFoundError):
            self.orders.get_order_by_id(99999999)
    def test_place_assign_deliver_keeps_rider_status_consistent(self):
        available = self.riders.get_available_riders()
        self.assertTrue(available, "needs at least one Available rider (run 02_insert_sample_data.sql)")
        rider_id = available[0].rider_id
        order = self.orders.place_order(1, 1, [(1, 1)])
        try:
            self.orders.assign_rider(order.order_id, rider_id)
            self.assertEqual(self.riders.get_rider_by_id(rider_id).status, "Busy")
            with self.assertRaises(RiderUnavailableError):
                self.orders.assign_rider(self.orders.place_order(2, 1, [(1, 1)]).order_id, rider_id)
            self.orders.mark_delivered(order.order_id)
            self.assertEqual(self.riders.get_rider_by_id(rider_id).status, "Available")
        finally:
            for o in self.orders.get_all_orders():
                if o.order_id > 210:
                    self.orders.delete_order(o.order_id)
    def test_queue_capacity_exception_on_full_restaurant(self):
        with self.assertRaises(RestaurantAtCapacityError):
            self.orders.place_order(1, 10, [(46, 1)])
    def test_wrong_restaurant_item_rejected(self):
        with self.assertRaises(InvalidMenuItemError):
            self.orders.place_order(1, 1, [(46, 1)])
    def test_foreign_key_delete_blocked(self):
        with self.assertRaises(DataAccessError):
            self.customers.delete_customer(1)
if __name__ == "__main__":
    unittest.main()
