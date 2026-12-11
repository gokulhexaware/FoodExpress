from datetime import datetime
from exception.food_express_errors import EmptyOrderError, RiderUnavailableError
class Order:
    PLACED = "Placed"
    PENDING_PAYMENT = "PendingPayment"
    CONFIRMED = "Confirmed"
    ASSIGNED = "Assigned"
    DELIVERED = "Delivered"
    CANCELLED = "Cancelled"
    STATUSES = (PLACED, PENDING_PAYMENT, CONFIRMED, ASSIGNED, DELIVERED, CANCELLED)
    def __init__(self, order_id=0, customer=None, restaurant=None, items=None, rider=None, status="Placed", order_date=None, total_amount=0.0):
        if items is not None and len(items) == 0:
            raise EmptyOrderError("An order must contain at least one item")
        self._order_id = order_id
        self._customer = customer
        self._restaurant = restaurant
        self._items = list(items) if items is not None else []
        for i in self._items:
            if i.order_id == 0:
                i.order_id = order_id
        self._rider = rider
        self._status = Order.PLACED
        self._order_date = order_date if order_date else datetime.now()
        self._delivered_at = None
        self._total_amount = float(total_amount)
        self.status = status
    @property
    def order_id(self):
        return self._order_id
    @order_id.setter
    def order_id(self, value):
        self._order_id = value
    @property
    def customer(self):
        return self._customer
    @customer.setter
    def customer(self, value):
        self._customer = value
    @property
    def restaurant(self):
        return self._restaurant
    @restaurant.setter
    def restaurant(self, value):
        self._restaurant = value
    @property
    def items(self):
        return self._items
    @items.setter
    def items(self, value):
        self._items = list(value)
    @property
    def rider(self):
        return self._rider
    @rider.setter
    def rider(self, value):
        self._rider = value
    @property
    def status(self):
        return self._status
    @status.setter
    def status(self, value):
        if value not in Order.STATUSES:
            raise ValueError("Status must be one of " + ", ".join(Order.STATUSES))
        self._status = value
    @property
    def order_date(self):
        return self._order_date
    @order_date.setter
    def order_date(self, value):
        self._order_date = value
    @property
    def delivered_at(self):
        return self._delivered_at
    @delivered_at.setter
    def delivered_at(self, value):
        self._delivered_at = value
    @property
    def total_amount(self):
        return self._total_amount
    @total_amount.setter
    def total_amount(self, value):
        if float(value) < 0:
            raise ValueError("Total amount must not be negative")
        self._total_amount = round(float(value), 2)
    def add_item(self, order_item):
        self._items.append(order_item)
    def calculate_total(self):
        if not self._items:
            raise EmptyOrderError("An order must contain at least one item")
        self._total_amount = round(sum(i.subtotal() for i in self._items), 2)
        return self._total_amount
    def assign_rider(self, rider):
        if rider.status == "Busy":
            raise RiderUnavailableError(f"Rider {rider.get_full_name()} is already BUSY")
        rider.accept_order(self)
        self._rider = rider
        self._status = Order.ASSIGNED
    def mark_delivered(self):
        if self._rider is None:
            raise ValueError("No rider is assigned to this order")
        self._status = Order.DELIVERED
        self._delivered_at = datetime.now()
        if self._rider.current_order is self:
            self._rider.complete_delivery()
    def is_delivered(self):
        return self._status == Order.DELIVERED
    def is_active(self):
        return self._status in (Order.PLACED, Order.CONFIRMED, Order.ASSIGNED)
    def to_dict(self):
        return {"order_id": self._order_id, "customer_id": self._customer.customer_id if self._customer else 0, "restaurant_id": self._restaurant.restaurant_id if self._restaurant else 0, "rider_id": self._rider.rider_id if self._rider else None, "status": self._status, "total_amount": self._total_amount}
    def __str__(self):
        cust = self._customer.get_full_name() if self._customer else "-"
        rest = self._restaurant.name if self._restaurant else "-"
        rider = self._rider.get_full_name() if self._rider else "-"
        return f"{self._order_id:<5}{cust:<22}{rest:<26}{rider:<20}{self._status:<15}Rs.{self._total_amount:<9.2f}{self._order_date:%Y-%m-%d %H:%M}"
