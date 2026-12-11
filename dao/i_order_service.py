from abc import ABC, abstractmethod
class IOrderService(ABC):
    @abstractmethod
    def get_order_by_id(self, order_id):
        pass
    @abstractmethod
    def get_all_orders(self):
        pass
    @abstractmethod
    def add_order(self, order_data):
        pass
    @abstractmethod
    def update_order(self, order_data):
        pass
    @abstractmethod
    def delete_order(self, order_id):
        pass
    @abstractmethod
    def place_order(self, customer_id, restaurant_id, items):
        pass
    @abstractmethod
    def checkout(self, order_id, card_number):
        pass
    @abstractmethod
    def assign_rider(self, order_id, rider_id):
        pass
    @abstractmethod
    def mark_delivered(self, order_id):
        pass
    @abstractmethod
    def calculate_total(self, order_id):
        pass
