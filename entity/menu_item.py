class MenuItem:
    def __init__(self, item_id=0, item_name="", price=0.0, restaurant_id=0):
        self._item_id = item_id
        self._item_name = item_name
        self._price = 0.0
        self._restaurant_id = restaurant_id
        self.price = price
    @property
    def item_id(self):
        return self._item_id
    @item_id.setter
    def item_id(self, value):
        self._item_id = value
    @property
    def item_name(self):
        return self._item_name
    @item_name.setter
    def item_name(self, value):
        self._item_name = value
    @property
    def price(self):
        return self._price
    @price.setter
    def price(self, value):
        if value is None or float(value) < 0:
            raise ValueError("Price must be non-negative")
        self._price = round(float(value), 2)
    @property
    def restaurant_id(self):
        return self._restaurant_id
    @restaurant_id.setter
    def restaurant_id(self, value):
        self._restaurant_id = value
    def update_price(self, new_price):
        self.price = new_price
    @staticmethod
    def from_dict(data):
        return MenuItem(data.get("item_id", 0), data.get("item_name", ""), data.get("price", 0), data.get("restaurant_id", 0))
    def to_dict(self):
        return {"item_id": self._item_id, "restaurant_id": self._restaurant_id, "item_name": self._item_name, "price": self._price}
    def __str__(self):
        return f"{self._item_id:<4}{self._item_name:<25}Rs.{self._price:<9.2f}Restaurant {self._restaurant_id}"
