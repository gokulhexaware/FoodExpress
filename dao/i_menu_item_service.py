from abc import ABC, abstractmethod
class IMenuItemService(ABC):
    @abstractmethod
    def get_menu_item_by_id(self, menu_item_id):
        pass
    @abstractmethod
    def get_all_menu_items(self):
        pass
    @abstractmethod
    def add_menu_item(self, menu_item_data):
        pass
    @abstractmethod
    def update_menu_item(self, menu_item_data):
        pass
    @abstractmethod
    def delete_menu_item(self, menu_item_id):
        pass
    @abstractmethod
    def update_price(self, menu_item_id, new_price):
        pass
    @abstractmethod
    def get_items_by_restaurant(self, restaurant_id):
        pass
