from abc import ABC, abstractmethod
class IRestaurantService(ABC):
    @abstractmethod
    def get_restaurant_by_id(self, restaurant_id):
        pass
    @abstractmethod
    def get_all_restaurants(self):
        pass
    @abstractmethod
    def add_restaurant(self, restaurant_data):
        pass
    @abstractmethod
    def update_restaurant(self, restaurant_data):
        pass
    @abstractmethod
    def delete_restaurant(self, restaurant_id):
        pass
    @abstractmethod
    def get_current_queue_size(self, restaurant_id):
        pass
    @abstractmethod
    def is_at_capacity(self, restaurant_id):
        pass
    @abstractmethod
    def get_menu(self, restaurant_id):
        pass
