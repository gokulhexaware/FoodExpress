from dao.i_customer_service import ICustomerService
from dao.i_restaurant_service import IRestaurantService
from dao.i_menu_item_service import IMenuItemService
from dao.i_rider_service import IRiderService
from dao.i_order_service import IOrderService
from dao.i_order_item_service import IOrderItemService
from dao.order_rules import prepare_order
from dao.payment_service import PaymentService
from entity.customer import Customer
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.rider import Rider
from entity.order import Order
from entity.order_item import OrderItem
from exception.food_express_errors import OrderNotFoundError, PaymentDeclinedError, InvalidMenuItemError
class MemoryStore:
    def __init__(self):
        self.data = {}
        self.next_id = 1
    def save(self, obj, attr):
        setattr(obj, attr, self.next_id)
        self.data[self.next_id] = obj
        self.next_id += 1
        return getattr(obj, attr)
class MemoryCustomerService(MemoryStore, ICustomerService):
    order_service = None
    def get_customer_by_id(self, customer_id):
        return self.data.get(customer_id)
    def get_all_customers(self):
        return list(self.data.values())
    def add_customer(self, customer_data):
        return self.save(Customer.from_dict(customer_data), "customer_id")
    def update_customer(self, customer_data):
        old = self.data.get(customer_data["customer_id"])
        if old is None:
            return False
        self.data[old.customer_id] = Customer.from_dict({**old.to_dict(), **customer_data})
        return True
    def delete_customer(self, customer_id):
        return self.data.pop(customer_id, None) is not None
    def get_order_history(self, customer_id):
        return [o for o in self.order_service.get_all_orders() if o.customer.customer_id == customer_id]
class MemoryRestaurantService(MemoryStore, IRestaurantService):
    order_service = None
    menu_item_service = None
    def get_restaurant_by_id(self, restaurant_id):
        return self.data.get(restaurant_id)
    def get_all_restaurants(self):
        return list(self.data.values())
    def add_restaurant(self, restaurant_data):
        return self.save(Restaurant.from_dict(restaurant_data), "restaurant_id")
    def update_restaurant(self, restaurant_data):
        old = self.data.get(restaurant_data["restaurant_id"])
        if old is None:
            return False
        self.data[old.restaurant_id] = Restaurant.from_dict({**old.to_dict(), **restaurant_data})
        return True
    def delete_restaurant(self, restaurant_id):
        return self.data.pop(restaurant_id, None) is not None
    def get_current_queue_size(self, restaurant_id):
        return len([o for o in self.order_service.get_all_orders() if o.restaurant.restaurant_id == restaurant_id and o.is_active()])
    def is_at_capacity(self, restaurant_id):
        r = self.data.get(restaurant_id)
        return r is not None and self.get_current_queue_size(restaurant_id) >= r.capacity_per_hour
    def get_menu(self, restaurant_id):
        return self.menu_item_service.get_items_by_restaurant(restaurant_id)
class MemoryMenuItemService(MemoryStore, IMenuItemService):
    def get_menu_item_by_id(self, menu_item_id):
        return self.data.get(menu_item_id)
    def get_all_menu_items(self):
        return list(self.data.values())
    def add_menu_item(self, menu_item_data):
        return self.save(MenuItem.from_dict(menu_item_data), "item_id")
    def update_menu_item(self, menu_item_data):
        old = self.data.get(menu_item_data["item_id"])
        if old is None:
            return False
        self.data[old.item_id] = MenuItem.from_dict({**old.to_dict(), **menu_item_data})
        return True
    def delete_menu_item(self, menu_item_id):
        return self.data.pop(menu_item_id, None) is not None
    def update_price(self, menu_item_id, new_price):
        item = self.data.get(menu_item_id)
        if item is None:
            return False
        item.update_price(new_price)
        return True
    def get_items_by_restaurant(self, restaurant_id):
        return [m for m in self.data.values() if m.restaurant_id == restaurant_id]
class MemoryRiderService(MemoryStore, IRiderService):
    def get_rider_by_id(self, rider_id):
        return self.data.get(rider_id)
    def get_all_riders(self):
        return list(self.data.values())
    def add_rider(self, rider_data):
        return self.save(Rider.from_dict(rider_data), "rider_id")
    def update_rider(self, rider_data):
        old = self.data.get(rider_data["rider_id"])
        if old is None:
            return False
        self.data[old.rider_id] = Rider.from_dict({**old.to_dict(), **rider_data})
        return True
    def delete_rider(self, rider_id):
        return self.data.pop(rider_id, None) is not None
    def get_available_riders(self):
        return [r for r in self.data.values() if r.status == Rider.AVAILABLE]
    def update_status(self, rider_id, status):
        rider = self.data.get(rider_id)
        if rider is None:
            return False
        rider.status = status
        return True
class MemoryOrderService(MemoryStore, IOrderService):
    def __init__(self, customer_service, restaurant_service, menu_item_service, rider_service, payment_service=None):
        super().__init__()
        self.customer_service = customer_service
        self.restaurant_service = restaurant_service
        self.menu_item_service = menu_item_service
        self.rider_service = rider_service
        self.payment_service = payment_service if payment_service is not None else PaymentService()
        self.next_item_id = 1
    def get_order_by_id(self, order_id):
        if order_id not in self.data:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return self.data[order_id]
    def get_all_orders(self):
        return list(self.data.values())
    def add_order(self, order_data):
        customer = self.customer_service.get_customer_by_id(order_data["customer_id"])
        restaurant = self.restaurant_service.get_restaurant_by_id(order_data["restaurant_id"])
        if customer is None or restaurant is None:
            raise ValueError("Customer or restaurant does not exist")
        rider = self.rider_service.get_rider_by_id(order_data["rider_id"]) if order_data.get("rider_id") else None
        order = Order(0, customer, restaurant, None, rider, order_data.get("status") or Order.PLACED, None, order_data.get("total_amount") or 0)
        return self.save(order, "order_id")
    def update_order(self, order_data):
        order = self.get_order_by_id(order_data["order_id"])
        if "status" in order_data:
            order.status = order_data["status"]
        if "total_amount" in order_data:
            order.total_amount = order_data["total_amount"]
        return True
    def delete_order(self, order_id):
        self.get_order_by_id(order_id)
        del self.data[order_id]
        return True
    def place_order(self, customer_id, restaurant_id, items):
        order = prepare_order(self.customer_service, self.restaurant_service, self.menu_item_service, customer_id, restaurant_id, items)
        for i in order.items:
            i.order_item_id = self.next_item_id
            self.next_item_id += 1
        self.save(order, "order_id")
        for i in order.items:
            i.order_id = order.order_id
        order.customer.place_order(order)
        return order
    def checkout(self, order_id, card_number):
        order = self.get_order_by_id(order_id)
        try:
            self.payment_service.charge(order.total_amount, card_number)
        except PaymentDeclinedError:
            order.status = Order.PENDING_PAYMENT
            raise
        order.status = Order.CONFIRMED
        return True
    def assign_rider(self, order_id, rider_id):
        order = self.get_order_by_id(order_id)
        rider = self.rider_service.get_rider_by_id(rider_id)
        if rider is None:
            raise ValueError(f"Rider {rider_id} does not exist")
        order.assign_rider(rider)
        return True
    def mark_delivered(self, order_id):
        self.get_order_by_id(order_id).mark_delivered()
        return True
    def calculate_total(self, order_id):
        return self.get_order_by_id(order_id).calculate_total()
class MemoryOrderItemService(IOrderItemService):
    def __init__(self, order_service, menu_item_service):
        self.order_service = order_service
        self.menu_item_service = menu_item_service
    def get_order_item_by_id(self, order_item_id):
        return next((i for i in self.get_all_order_items() if i.order_item_id == order_item_id), None)
    def get_all_order_items(self):
        return [i for o in self.order_service.get_all_orders() for i in o.items]
    def add_order_item(self, order_item_data):
        order = self.order_service.get_order_by_id(order_item_data["order_id"])
        menu_item = self.menu_item_service.get_menu_item_by_id(order_item_data["item_id"])
        if menu_item is None or menu_item.restaurant_id != order.restaurant.restaurant_id:
            raise InvalidMenuItemError(f"Item {order_item_data['item_id']} does not belong to the restaurant of order {order.order_id}")
        item = OrderItem(self.order_service.next_item_id, menu_item, order_item_data["quantity"], order.order_id)
        self.order_service.next_item_id += 1
        order.add_item(item)
        order.calculate_total()
        return item.order_item_id
    def update_order_item(self, order_item_data):
        item = self.get_order_item_by_id(order_item_data["order_item_id"])
        if item is None:
            return False
        if "quantity" in order_item_data:
            item.quantity = order_item_data["quantity"]
        self.order_service.get_order_by_id(item.order_id).calculate_total()
        return True
    def delete_order_item(self, order_item_id):
        item = self.get_order_item_by_id(order_item_id)
        if item is None:
            return False
        order = self.order_service.get_order_by_id(item.order_id)
        order.items.remove(item)
        if order.items:
            order.calculate_total()
        return True
    def get_subtotal(self, order_item_id):
        item = self.get_order_item_by_id(order_item_id)
        return item.subtotal() if item else None
    def get_items_by_order(self, order_id):
        return list(self.order_service.get_order_by_id(order_id).items)
def build_memory_services():
    customers, restaurants, menu_items, riders = MemoryCustomerService(), MemoryRestaurantService(), MemoryMenuItemService(), MemoryRiderService()
    orders = MemoryOrderService(customers, restaurants, menu_items, riders)
    order_items = MemoryOrderItemService(orders, menu_items)
    customers.order_service = orders
    restaurants.order_service = orders
    restaurants.menu_item_service = menu_items
    return {"customer": customers, "restaurant": restaurants, "menu_item": menu_items, "rider": riders, "order": orders, "order_item": order_items}
