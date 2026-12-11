from abc import ABC, abstractmethod
class IOrderItemService(ABC):
    @abstractmethod
    def get_order_item_by_id(self, order_item_id):
        pass
    @abstractmethod
    def get_all_order_items(self):
        pass
    @abstractmethod
    def add_order_item(self, order_item_data):
        pass
    @abstractmethod
    def update_order_item(self, order_item_data):
        pass
    @abstractmethod
    def delete_order_item(self, order_item_id):
        pass
    @abstractmethod
    def get_subtotal(self, order_item_id):
        pass
    @abstractmethod
    def get_items_by_order(self, order_id):
        pass
