from datetime import datetime
from dao import session_tracker
from dao.i_order_service import IOrderService
from dao.database_context import DatabaseContext
from dao.order_rules import prepare_order
from dao.payment_service import PaymentService
from dao.row_mappers import ORDER_SELECT, ORDER_ITEM_SELECT, build_order, build_order_item
from entity.order import Order
from exception.food_express_errors import OrderNotFoundError, RiderUnavailableError, PaymentDeclinedError
from util.db_connection import DBConnection
FREE_RIDER_SQL = ("UPDATE Rider SET Status = 'Available' WHERE RiderID = ? AND Status = 'Busy' "
                  "AND NOT EXISTS (SELECT 1 FROM [Order] WHERE RiderID = ? AND Status = 'Assigned')")
class OrderService(IOrderService):
    connection = None
    def __init__(self, customer_service=None, restaurant_service=None, menu_item_service=None, rider_service=None, payment_service=None, context=None):
        if context is None:
            OrderService.connection = DBConnection.get_connection()
            context = DatabaseContext(OrderService.connection)
        self.context = context
        if customer_service is None:
            from dao.customer_service import CustomerService
            customer_service = CustomerService()
        if restaurant_service is None:
            from dao.restaurant_service import RestaurantService
            restaurant_service = RestaurantService()
        if menu_item_service is None:
            from dao.menu_item_service import MenuItemService
            menu_item_service = MenuItemService()
        if rider_service is None:
            from dao.rider_service import RiderService
            rider_service = RiderService()
        self.customer_service = customer_service
        self.restaurant_service = restaurant_service
        self.menu_item_service = menu_item_service
        self.rider_service = rider_service
        self.payment_service = payment_service if payment_service is not None else PaymentService()
    def apply_tracking(self, order):
        order.delivered_at = session_tracker.delivered_times.get(order.order_id)
        return order
    def sync_rider(self, c, rider_id, status):
        if rider_id is None:
            return
        if status == Order.ASSIGNED:
            c.execute("UPDATE Rider SET Status = 'Busy' WHERE RiderID = ?", (rider_id,))
            session_tracker.idle_since.pop(rider_id, None)
        elif status in (Order.DELIVERED, Order.CANCELLED):
            if c.execute(FREE_RIDER_SQL, (rider_id, rider_id)) > 0:
                session_tracker.idle_since[rider_id] = datetime.now()
    def get_order_by_id(self, order_id):
        row = self.context.fetch_one(ORDER_SELECT + " WHERE o.OrderID = ?", (order_id,))
        if row is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        order = build_order(row)
        order.items = [build_order_item(r) for r in self.context.fetch_all(ORDER_ITEM_SELECT + " WHERE oi.OrderID = ? ORDER BY oi.OrderItemID", (order_id,))]
        return self.apply_tracking(order)
    def get_all_orders(self):
        orders = [build_order(r) for r in self.context.fetch_all(ORDER_SELECT + " ORDER BY o.OrderID")]
        by_order = {}
        for r in self.context.fetch_all(ORDER_ITEM_SELECT + " ORDER BY oi.OrderItemID"):
            by_order.setdefault(r[1], []).append(build_order_item(r))
        for o in orders:
            o.items = by_order.get(o.order_id, [])
            self.apply_tracking(o)
        return orders
    def add_order(self, order_data):
        status = order_data.get("status") or Order.PLACED
        total = order_data.get("total_amount") or 0
        check = Order(0, status=status, total_amount=total)
        rider_id = order_data.get("rider_id") or None
        sql = "INSERT INTO [Order] (CustomerID, RestaurantID, RiderID, Status, TotalAmount) OUTPUT INSERTED.OrderID VALUES (?, ?, ?, ?, ?)"
        def work(c):
            new_id = c.insert(sql, (order_data["customer_id"], order_data["restaurant_id"], rider_id, check.status, check.total_amount))
            self.sync_rider(c, rider_id, check.status)
            return new_id
        return self.context.run_in_transaction(work)
    def update_order(self, order_data):
        old = self.get_order_by_id(order_data["order_id"])
        d = {**old.to_dict(), **order_data}
        d["rider_id"] = d["rider_id"] or None
        check = Order(0, status=d["status"], total_amount=d["total_amount"])
        old_rider = old.rider.rider_id if old.rider else None
        sql = "UPDATE [Order] SET CustomerID = ?, RestaurantID = ?, RiderID = ?, Status = ?, TotalAmount = ? WHERE OrderID = ?"
        def work(c):
            n = c.execute(sql, (d["customer_id"], d["restaurant_id"], d["rider_id"], check.status, check.total_amount, d["order_id"]))
            if old_rider is not None and old_rider != d["rider_id"]:
                self.sync_rider(c, old_rider, Order.CANCELLED)
            self.sync_rider(c, d["rider_id"], check.status)
            return n
        done = self.context.run_in_transaction(work) > 0
        if done and check.status == Order.DELIVERED and old.status != Order.DELIVERED:
            session_tracker.delivered_times[d["order_id"]] = datetime.now()
        return done
    def delete_order(self, order_id):
        old = self.get_order_by_id(order_id)
        rider_id = old.rider.rider_id if old.rider else None
        def work(c):
            c.execute("DELETE FROM OrderItem WHERE OrderID = ?", (order_id,))
            n = c.execute("DELETE FROM [Order] WHERE OrderID = ?", (order_id,))
            self.sync_rider(c, rider_id, Order.CANCELLED)
            return n
        return self.context.run_in_transaction(work) > 0
    def place_order(self, customer_id, restaurant_id, items):
        order = prepare_order(self.customer_service, self.restaurant_service, self.menu_item_service, customer_id, restaurant_id, items)
        order_sql = "INSERT INTO [Order] (CustomerID, RestaurantID, Status, TotalAmount) OUTPUT INSERTED.OrderID VALUES (?, ?, 'Placed', ?)"
        item_sql = "INSERT INTO OrderItem (OrderID, ItemID, Quantity) VALUES (?, ?, ?)"
        def work(c):
            new_id = c.insert(order_sql, (customer_id, restaurant_id, order.total_amount))
            for i in order.items:
                c.execute(item_sql, (new_id, i.menu_item.item_id, i.quantity))
            return new_id
        order.order_id = self.context.run_in_transaction(work)
        return order
    def checkout(self, order_id, card_number):
        order = self.get_order_by_id(order_id)
        if order.status not in (Order.PLACED, Order.PENDING_PAYMENT):
            raise ValueError(f"Order {order_id} is {order.status} and cannot be paid")
        try:
            self.payment_service.charge(order.total_amount, card_number)
        except PaymentDeclinedError:
            self.set_status(order_id, Order.PENDING_PAYMENT)
            raise
        self.set_status(order_id, Order.CONFIRMED)
        return True
    def set_status(self, order_id, status):
        return self.context.run_in_transaction(lambda c: c.execute("UPDATE [Order] SET Status = ? WHERE OrderID = ?", (status, order_id))) > 0
    def assign_rider(self, order_id, rider_id):
        order = self.get_order_by_id(order_id)
        if order.status not in (Order.PLACED, Order.CONFIRMED):
            raise ValueError(f"Order {order_id} is {order.status} and cannot be assigned a rider")
        rider = self.rider_service.get_rider_by_id(rider_id)
        if rider is None:
            raise ValueError(f"Rider {rider_id} does not exist")
        order.assign_rider(rider)
        def work(c):
            c.execute("UPDATE [Order] SET RiderID = ?, Status = 'Assigned' WHERE OrderID = ?", (rider_id, order_id))
            if c.execute("UPDATE Rider SET Status = 'Busy' WHERE RiderID = ? AND Status = 'Available'", (rider_id,)) == 0:
                raise RiderUnavailableError(f"Rider {rider.get_full_name()} is no longer AVAILABLE")
        self.context.run_in_transaction(work)
        session_tracker.idle_since.pop(rider_id, None)
        return True
    def mark_delivered(self, order_id):
        order = self.get_order_by_id(order_id)
        if order.status != Order.ASSIGNED:
            raise ValueError(f"Order {order_id} is {order.status}, only an Assigned order can be delivered")
        order.mark_delivered()
        rider_id = order.rider.rider_id
        def work(c):
            c.execute("UPDATE [Order] SET Status = 'Delivered' WHERE OrderID = ?", (order_id,))
            self.sync_rider(c, rider_id, Order.DELIVERED)
        self.context.run_in_transaction(work)
        session_tracker.delivered_times[order_id] = order.delivered_at
        return True
    def calculate_total(self, order_id):
        order = self.get_order_by_id(order_id)
        total = order.calculate_total()
        self.context.run_in_transaction(lambda c: c.execute("UPDATE [Order] SET TotalAmount = ? WHERE OrderID = ?", (total, order_id)))
        return total
