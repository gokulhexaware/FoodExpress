class OrderItem:
    def __init__(self, order_item_id=0, menu_item=None, quantity=1, order_id=0):
        self._order_item_id = order_item_id
        self._menu_item = menu_item
        self._order_id = order_id
        self._quantity = 1
        self.quantity = quantity
    @property
    def order_item_id(self):
        return self._order_item_id
    @order_item_id.setter
    def order_item_id(self, value):
        self._order_item_id = value
    @property
    def menu_item(self):
        return self._menu_item
    @menu_item.setter
    def menu_item(self, value):
        self._menu_item = value
    @property
    def order_id(self):
        return self._order_id
    @order_id.setter
    def order_id(self, value):
        self._order_id = value
    @property
    def quantity(self):
        return self._quantity
    @quantity.setter
    def quantity(self, value):
        if value is None or int(value) <= 0:
            raise ValueError("Quantity must be greater than zero")
        self._quantity = int(value)
    def subtotal(self):
        return round(self._menu_item.price * self._quantity, 2)
    @staticmethod
    def from_dict(data):
        from entity.menu_item import MenuItem
        return OrderItem(data.get("order_item_id", 0), MenuItem(data.get("item_id", 0)), data.get("quantity", 1), data.get("order_id", 0))
    def to_dict(self):
        return {"order_item_id": self._order_item_id, "order_id": self._order_id, "item_id": self._menu_item.item_id, "quantity": self._quantity}
    def __str__(self):
        return f"{self._order_item_id:<5}Order {self._order_id:<5}{self._menu_item.item_name:<25}x{self._quantity:<4}Rs.{self.subtotal():.2f}"
