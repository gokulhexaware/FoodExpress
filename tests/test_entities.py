import unittest
from entity.customer import Customer
from entity.rider import Rider
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from entity.person import Person
from exception.food_express_errors import EmptyOrderError, RiderUnavailableError, RestaurantAtCapacityError
from tests.helpers import make_customer, make_restaurant, make_order
class TestEntities(unittest.TestCase):
    def test_person_is_abstract(self):
        with self.assertRaises(TypeError):
            Person()
    def test_blank_phone_rejected(self):
        for phone in ["", "   ", None]:
            with self.subTest(phone=phone):
                with self.assertRaises(ValueError):
                    Customer(1, "Virat", "Kohli", "x").phone = phone
    def test_full_name(self):
        self.assertEqual(make_customer(1, "Virat", "Kohli").get_full_name(), "Virat Kohli")
    def test_polymorphism_same_call_different_result(self):
        people = [make_customer(), Rider(1, "Jasprit", "Bumrah", "9000000001", "Bike", "Available")]
        roles = [p.get_role() for p in people]
        self.assertEqual(roles, ["Customer", "Rider"])
        self.assertIn("lives at", people[0].describe())
        self.assertIn("rides a Bike", people[1].describe())
    def test_menu_price_boundary(self):
        for price, ok in [(-0.01, False), (0, True), (0.01, True), (250, True)]:
            with self.subTest(price=price):
                if ok:
                    self.assertEqual(MenuItem(1, "Raita", price).price, round(price, 2))
                else:
                    with self.assertRaises(ValueError):
                        MenuItem(1, "Raita", price)
    def test_update_price_negative_rejected(self):
        item = MenuItem(1, "Raita", 40)
        with self.assertRaises(ValueError):
            item.update_price(-1)
        self.assertEqual(item.price, 40)
    def test_quantity_boundary(self):
        item = MenuItem(1, "Raita", 40)
        for qty, ok in [(-1, False), (0, False), (1, True), (5, True)]:
            with self.subTest(qty=qty):
                if ok:
                    self.assertEqual(OrderItem(1, item, qty).quantity, qty)
                else:
                    with self.assertRaises(ValueError):
                        OrderItem(1, item, qty)
    def test_subtotal(self):
        self.assertEqual(OrderItem(1, MenuItem(1, "Raita", 40.5), 3).subtotal(), 121.5)
    def test_order_total(self):
        self.assertEqual(make_order(qty=3, price=100).calculate_total(), 300)
    def test_order_constructor_rejects_empty_items(self):
        with self.assertRaises(EmptyOrderError):
            Order(1, make_customer(), make_restaurant(), [])
    def test_order_total_on_empty_order_rejected(self):
        with self.assertRaises(EmptyOrderError):
            Order(1, make_customer(), make_restaurant()).calculate_total()
    def test_busy_rider_cannot_accept(self):
        rider = Rider(1, "Ravindra", "Jadeja", "9", "Bike", "Busy")
        with self.assertRaises(RiderUnavailableError):
            rider.accept_order(make_order())
    def test_assign_rider_then_deliver_updates_status(self):
        rider = Rider(1, "Jasprit", "Bumrah", "9", "Bike", "Available")
        order = make_order()
        order.assign_rider(rider)
        self.assertEqual((rider.status, order.status), ("Busy", "Assigned"))
        order.mark_delivered()
        self.assertEqual((rider.status, order.status), ("Available", "Delivered"))
        self.assertIsNotNone(order.delivered_at)
    def test_restaurant_queue_cannot_exceed_capacity(self):
        r = Restaurant(1, "Eden Tandoor", "North Indian", "Kolkata", 2)
        with self.assertRaises(ValueError):
            r.current_queue_size = 3
    def test_restaurant_accept_order_until_capacity(self):
        r = Restaurant(1, "Eden Tandoor", "North Indian", "Kolkata", 2)
        r.accept_order(None)
        r.accept_order(None)
        self.assertTrue(r.is_at_capacity())
        with self.assertRaises(RestaurantAtCapacityError):
            r.accept_order(None)
    def test_invalid_rider_status_rejected(self):
        with self.assertRaises(ValueError):
            Rider(1, "Rohit", "Sharma", "9", "Bike", "Flying")
if __name__ == "__main__":
    unittest.main()
