from entity.person import Person
class Customer(Person):
    def __init__(self, customer_id=0, first_name="", last_name="", phone=None, address=""):
        super().__init__(first_name, last_name, phone)
        self._customer_id = customer_id
        self._address = address
        self._order_history = []
    @property
    def customer_id(self):
        return self._customer_id
    @customer_id.setter
    def customer_id(self, value):
        self._customer_id = value
    @property
    def address(self):
        return self._address
    @address.setter
    def address(self, value):
        self._address = value
    @property
    def order_history(self):
        return self._order_history
    @order_history.setter
    def order_history(self, value):
        self._order_history = list(value)
    def place_order(self, order):
        if order is None:
            raise ValueError("Order must not be None")
        if order.customer is None:
            order.customer = self
        self._order_history.append(order)
        return order
    def get_role(self):
        return "Customer"
    def describe(self):
        return f"Customer {self.get_full_name()} lives at {self._address} and has {len(self._order_history)} order(s)"
    @staticmethod
    def from_dict(data):
        return Customer(data.get("customer_id", 0), data.get("first_name", ""), data.get("last_name", ""), data.get("phone", ""), data.get("address", ""))
    def to_dict(self):
        return {"customer_id": self._customer_id, "first_name": self._first_name, "last_name": self._last_name, "phone": self._phone, "address": self._address}
    def __str__(self):
        return f"{self._customer_id:<4}{self.get_full_name():<25}{self._phone:<14}{self._address}"
