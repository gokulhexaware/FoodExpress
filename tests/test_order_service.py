import unittest
from unittest.mock import MagicMock
import pyodbc
from dao.payment_service import PaymentService
from entity.menu_item import MenuItem
from entity.order import Order
from entity.rider import Rider
from exception.food_express_errors import *
from tests.helpers import make_service, make_order, make_restaurant
def inserted_into(cursor, table):
    return [c for c in cursor.execute.call_args_list if f"INSERT INTO {table}" in c.args[0]]
class TestOrderService(unittest.TestCase):
    def test_tc01_empty_order_raises(self):
        service, conn, cursor, _ = make_service()
        with self.assertRaises(EmptyOrderError):
            service.place_order(1, 1, [])
        cursor.execute.assert_not_called()
    def test_tc01_valid_items_do_not_raise(self):
        service, *_ = make_service()
        self.assertEqual(service.place_order(1, 1, [(1, 1)]).order_id, 55)
    def test_tc02_restaurant_at_capacity_raises(self):
        service, conn, cursor, _ = make_service(at_capacity=True)
        with self.assertRaises(RestaurantAtCapacityError):
            service.place_order(1, 1, [(1, 1)])
        cursor.execute.assert_not_called()
    def test_tc02_below_capacity_does_not_raise(self):
        service, *_ = make_service(at_capacity=False)
        service.place_order(1, 1, [(1, 1)])
    def test_tc04_item_from_other_restaurant_raises(self):
        service, conn, cursor, _ = make_service()
        with self.assertRaises(InvalidMenuItemError):
            service.place_order(1, 1, [(3, 1)])
        cursor.execute.assert_not_called()
    def test_tc04_unknown_item_raises(self):
        service, *_ = make_service()
        with self.assertRaises(InvalidMenuItemError):
            service.place_order(1, 1, [(999, 1)])
    def test_tc10_order_saved_once_with_mocked_dao(self):
        service, conn, cursor, _ = make_service()
        order = service.place_order(1, 1, [(1, 2), (2, 1)])
        self.assertEqual(order.order_id, 55)
        self.assertEqual(order.total_amount, 480)
        self.assertEqual(len(inserted_into(cursor, "[Order]")), 1)
        self.assertEqual(len(inserted_into(cursor, "OrderItem")), 2)
        conn.commit.assert_called_once()
        conn.rollback.assert_not_called()
    def test_place_order_rolls_back_when_database_fails(self):
        service, conn, cursor, _ = make_service()
        cursor.execute.side_effect = pyodbc.Error("boom")
        with self.assertRaises(DataAccessError) as cm:
            service.place_order(1, 1, [(1, 1)])
        self.assertIsInstance(cm.exception.__cause__, pyodbc.Error)
        conn.rollback.assert_called_once()
        conn.commit.assert_not_called()
    def test_tc05_payment_declined_order_not_confirmed(self):
        service, conn, cursor, _ = make_service()
        service.payment_service = PaymentService()
        service.get_order_by_id = MagicMock(return_value=make_order())
        with self.assertRaises(PaymentDeclinedError):
            service.checkout(1, "1234")
        params = [c.args[1] for c in cursor.execute.call_args_list]
        self.assertIn(("PendingPayment", 1), params)
        self.assertNotIn(("Confirmed", 1), params)
    def test_tc05_valid_card_confirms_order(self):
        service, conn, cursor, _ = make_service()
        service.get_order_by_id = MagicMock(return_value=make_order())
        self.assertTrue(service.checkout(1, "4111 1111 1111 1111"))
        self.assertIn(("Confirmed", 1), [c.args[1] for c in cursor.execute.call_args_list])
    def test_tc03_assign_busy_rider_raises(self):
        service, conn, cursor, riders = make_service()
        service.get_order_by_id = MagicMock(return_value=make_order())
        riders.get_rider_by_id.return_value = Rider(2, "Ravindra", "Jadeja", None, "Bike", "Busy")
        with self.assertRaises(RiderUnavailableError):
            service.assign_rider(1, 2)
        conn.commit.assert_not_called()
    def test_tc03_assign_available_rider_works(self):
        service, conn, cursor, riders = make_service()
        service.get_order_by_id = MagicMock(return_value=make_order())
        riders.get_rider_by_id.return_value = Rider(3, "Jasprit", "Bumrah", None, "Bike", "Available")
        cursor.rowcount = 1
        self.assertTrue(service.assign_rider(1, 3))
        conn.commit.assert_called_once()
    def test_assign_rider_rolls_back_when_rider_taken_meanwhile(self):
        service, conn, cursor, riders = make_service()
        service.get_order_by_id = MagicMock(return_value=make_order())
        riders.get_rider_by_id.return_value = Rider(3, "Jasprit", "Bumrah", None, "Bike", "Available")
        cursor.rowcount = 0
        with self.assertRaises(RiderUnavailableError):
            service.assign_rider(1, 3)
        conn.rollback.assert_called_once()
    def test_tc07_order_not_found_message(self):
        service, conn, cursor, _ = make_service()
        cursor.fetchall.return_value = []
        with self.assertRaises(OrderNotFoundError) as cm:
            service.get_order_by_id(999)
        self.assertEqual(str(cm.exception), "Order 999 not found")
    def test_unknown_customer_rejected_before_saving(self):
        service, conn, cursor, _ = make_service(customer=False)
        with self.assertRaises(ValueError):
            service.place_order(77, 1, [(1, 1)])
        cursor.execute.assert_not_called()
if __name__ == "__main__":
    unittest.main()
