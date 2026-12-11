import unittest
from datetime import datetime, timedelta
from unittest.mock import MagicMock
from dao.dispatch_service import DispatchService
from dao.delivery_monitor_service import DeliveryMonitorService
from dao.i_order_service import IOrderService
from dao.i_rider_service import IRiderService
from entity.rider import Rider
from exception.food_express_errors import RiderUnavailableError, DeliveryTimeoutError
from tests.helpers import make_order
class TestDispatch(unittest.TestCase):
    def test_dispatcher_retries_with_next_rider(self):
        orders = MagicMock(spec=IOrderService)
        riders = MagicMock(spec=IRiderService)
        orders.get_order_by_id.return_value = make_order()
        riders.get_all_riders.return_value = [Rider(i, "R", str(i), None, "Bike", "Available") for i in (1, 2, 3)]
        orders.assign_rider.side_effect = [RiderUnavailableError("busy"), RiderUnavailableError("busy"), True]
        rider = DispatchService(orders, riders).auto_assign(1)
        self.assertEqual(orders.assign_rider.call_count, 3)
        self.assertIn(rider.rider_id, (1, 2, 3))
    def test_dispatcher_raises_when_nobody_is_free(self):
        orders = MagicMock(spec=IOrderService)
        riders = MagicMock(spec=IRiderService)
        orders.get_order_by_id.return_value = make_order()
        riders.get_all_riders.return_value = [Rider(1, "R", "1", None, "Bike", "Busy")]
        orders.assign_rider.side_effect = RiderUnavailableError("busy")
        with self.assertRaises(RiderUnavailableError):
            DispatchService(orders, riders).auto_assign(1)
class TestDeliveryMonitor(unittest.TestCase):
    def setUp(self):
        self.orders = MagicMock(spec=IOrderService)
        self.monitor = DeliveryMonitorService(self.orders, 60)
    def test_tc06_undelivered_past_window_raises(self):
        late = make_order(status="Assigned", order_date=datetime.now() - timedelta(minutes=90))
        with self.assertRaises(DeliveryTimeoutError) as cm:
            self.monitor.check_order(late)
        self.assertIn("limit 60", str(cm.exception))
    def test_tc06_within_window_does_not_raise(self):
        self.assertTrue(self.monitor.check_order(make_order(status="Assigned", order_date=datetime.now() - timedelta(minutes=30))))
    def test_delivered_order_never_times_out(self):
        self.assertTrue(self.monitor.check_order(make_order(status="Delivered", order_date=datetime.now() - timedelta(days=2))))
    def test_window_boundary(self):
        now = datetime.now()
        for minutes, late in [(59, False), (60, False), (61, True)]:
            with self.subTest(minutes=minutes):
                order = make_order(status="Placed", order_date=now - timedelta(minutes=minutes))
                if late:
                    with self.assertRaises(DeliveryTimeoutError):
                        self.monitor.check_order(order, now)
                else:
                    self.assertTrue(self.monitor.check_order(order, now))
    def test_check_timeouts_escalates_only_late_orders(self):
        self.orders.get_all_orders.return_value = [make_order(status="Assigned", order_date=datetime.now() - timedelta(minutes=120)), make_order(status="Placed")]
        found = self.monitor.check_timeouts()
        self.assertEqual(len(found), 1)
        self.assertIn("escalated to dispatcher", found[0])
    def test_check_timeouts_empty_list(self):
        self.orders.get_all_orders.return_value = []
        self.assertEqual(self.monitor.check_timeouts(), [])
if __name__ == "__main__":
    unittest.main()
