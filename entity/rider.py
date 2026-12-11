from datetime import datetime
from entity.person import Person
from exception.food_express_errors import RiderUnavailableError
class Rider(Person):
    AVAILABLE = "Available"
    BUSY = "Busy"
    OFFLINE = "Offline"
    def __init__(self, rider_id=0, first_name="", last_name="", phone=None, vehicle_type="", status="Offline"):
        super().__init__(first_name, last_name, phone)
        self._rider_id = rider_id
        self._vehicle_type = vehicle_type
        self._status = Rider.OFFLINE
        self._current_order = None
        self._available_since = None
        self.status = status
    @property
    def rider_id(self):
        return self._rider_id
    @rider_id.setter
    def rider_id(self, value):
        self._rider_id = value
    @property
    def vehicle_type(self):
        return self._vehicle_type
    @vehicle_type.setter
    def vehicle_type(self, value):
        self._vehicle_type = value
    @property
    def status(self):
        return self._status
    @status.setter
    def status(self, value):
        value = str(value).strip().capitalize()
        if value not in (Rider.AVAILABLE, Rider.BUSY, Rider.OFFLINE):
            raise ValueError("Status must be Available, Busy or Offline")
        if value == Rider.AVAILABLE and self._status != Rider.AVAILABLE:
            self._available_since = datetime.now()
        self._status = value
    @property
    def current_order(self):
        return self._current_order
    @current_order.setter
    def current_order(self, value):
        self._current_order = value
    @property
    def available_since(self):
        return self._available_since
    @available_since.setter
    def available_since(self, value):
        self._available_since = value
    def accept_order(self, order):
        if self._status == Rider.BUSY:
            raise RiderUnavailableError(f"Rider {self.get_full_name()} is BUSY and cannot accept a new order")
        if self._status != Rider.AVAILABLE:
            raise RiderUnavailableError(f"Rider {self.get_full_name()} is {self._status.upper()}, not AVAILABLE")
        self._current_order = order
        self._status = Rider.BUSY
        self._available_since = None
    def complete_delivery(self):
        if self._current_order is None:
            raise ValueError("Rider has no current order to complete")
        order = self._current_order
        self._current_order = None
        self._status = Rider.AVAILABLE
        self._available_since = datetime.now()
        if not order.is_delivered():
            order.mark_delivered()
    def get_role(self):
        return "Rider"
    def describe(self):
        return f"Rider {self.get_full_name()} rides a {self._vehicle_type} and is {self._status}"
    @staticmethod
    def from_dict(data):
        return Rider(data.get("rider_id", 0), data.get("first_name", ""), data.get("last_name", ""), None, data.get("vehicle_type", ""), data.get("status", "Offline"))
    def to_dict(self):
        return {"rider_id": self._rider_id, "first_name": self._first_name, "last_name": self._last_name, "vehicle_type": self._vehicle_type, "status": self._status}
    def __str__(self):
        return f"{self._rider_id:<4}{self.get_full_name():<25}{self._vehicle_type:<10}{self._status}"
