from exception.food_express_errors import RestaurantAtCapacityError
class Restaurant:
    def __init__(self, restaurant_id=0, name="", cuisine="", city="", capacity_per_hour=0, menu=None, current_queue_size=0):
        self._restaurant_id = restaurant_id
        self._name = name
        self._cuisine = cuisine
        self._city = city
        self._capacity_per_hour = 0
        self._current_queue_size = 0
        self._menu = list(menu) if menu else []
        self.capacity_per_hour = capacity_per_hour
        self.current_queue_size = current_queue_size
    @property
    def restaurant_id(self):
        return self._restaurant_id
    @restaurant_id.setter
    def restaurant_id(self, value):
        self._restaurant_id = value
    @property
    def name(self):
        return self._name
    @name.setter
    def name(self, value):
        self._name = value
    @property
    def cuisine(self):
        return self._cuisine
    @cuisine.setter
    def cuisine(self, value):
        self._cuisine = value
    @property
    def city(self):
        return self._city
    @city.setter
    def city(self, value):
        self._city = value
    @property
    def capacity_per_hour(self):
        return self._capacity_per_hour
    @capacity_per_hour.setter
    def capacity_per_hour(self, value):
        if int(value) < 0:
            raise ValueError("Capacity per hour must not be negative")
        self._capacity_per_hour = int(value)
    @property
    def current_queue_size(self):
        return self._current_queue_size
    @current_queue_size.setter
    def current_queue_size(self, value):
        if int(value) < 0:
            raise ValueError("Queue size must not be negative")
        if int(value) > self._capacity_per_hour:
            raise ValueError("Current queue size cannot exceed capacity per hour")
        self._current_queue_size = int(value)
    @property
    def menu(self):
        return self._menu
    @menu.setter
    def menu(self, value):
        self._menu = list(value)
    def add_menu_item(self, menu_item):
        self._menu.append(menu_item)
    def is_at_capacity(self):
        return self._current_queue_size >= self._capacity_per_hour
    def accept_order(self, order):
        if self.is_at_capacity():
            raise RestaurantAtCapacityError(f"{self._name} has reached its capacity of {self._capacity_per_hour} orders per hour")
        self._current_queue_size += 1
    @staticmethod
    def from_dict(data):
        return Restaurant(data.get("restaurant_id", 0), data.get("name", ""), data.get("cuisine", ""), data.get("city", ""), data.get("capacity_per_hour", 0))
    def to_dict(self):
        return {"restaurant_id": self._restaurant_id, "name": self._name, "cuisine": self._cuisine, "city": self._city, "capacity_per_hour": self._capacity_per_hour}
    def __str__(self):
        return f"{self._restaurant_id:<4}{self._name:<27}{self._cuisine:<15}{self._city:<12}{self._capacity_per_hour}"
