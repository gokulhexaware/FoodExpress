from dao.i_restaurant_service import IRestaurantService
from dao.database_context import DatabaseContext
from dao.row_mappers import RESTAURANT_SELECT, MENU_ITEM_SELECT, ACTIVE_QUEUE_SQL, build_restaurant, build_menu_item
from entity.restaurant import Restaurant
from util.db_connection import DBConnection
class RestaurantService(IRestaurantService):
    connection = None
    def __init__(self, context=None):
        if context is None:
            RestaurantService.connection = DBConnection.get_connection()
            context = DatabaseContext(RestaurantService.connection)
        self.context = context
    def get_restaurant_by_id(self, restaurant_id):
        row = self.context.fetch_one(RESTAURANT_SELECT + " WHERE RestaurantID = ?", (restaurant_id,))
        if row is None:
            return None
        r = build_restaurant(row)
        r.menu = self.get_menu(restaurant_id)
        r.current_queue_size = min(self.get_current_queue_size(restaurant_id), r.capacity_per_hour)
        return r
    def get_all_restaurants(self):
        return [build_restaurant(r) for r in self.context.fetch_all(RESTAURANT_SELECT + " ORDER BY RestaurantID")]
    def add_restaurant(self, restaurant_data):
        r = Restaurant.from_dict(restaurant_data)
        sql = "INSERT INTO Restaurant (Name, Cuisine, City, CapacityPerHour) OUTPUT INSERTED.RestaurantID VALUES (?, ?, ?, ?)"
        return self.context.run_in_transaction(lambda x: x.insert(sql, (r.name, r.cuisine, r.city, r.capacity_per_hour)))
    def update_restaurant(self, restaurant_data):
        old = self.get_restaurant_by_id(restaurant_data["restaurant_id"])
        if old is None:
            return False
        r = Restaurant.from_dict({**old.to_dict(), **restaurant_data})
        sql = "UPDATE Restaurant SET Name = ?, Cuisine = ?, City = ?, CapacityPerHour = ? WHERE RestaurantID = ?"
        return self.context.run_in_transaction(lambda x: x.execute(sql, (r.name, r.cuisine, r.city, r.capacity_per_hour, r.restaurant_id))) > 0
    def delete_restaurant(self, restaurant_id):
        return self.context.run_in_transaction(lambda x: x.execute("DELETE FROM Restaurant WHERE RestaurantID = ?", (restaurant_id,))) > 0
    def get_current_queue_size(self, restaurant_id):
        return int(self.context.fetch_one(ACTIVE_QUEUE_SQL, (restaurant_id,))[0])
    def is_at_capacity(self, restaurant_id):
        row = self.context.fetch_one("SELECT CapacityPerHour FROM Restaurant WHERE RestaurantID = ?", (restaurant_id,))
        if row is None:
            return False
        return self.get_current_queue_size(restaurant_id) >= int(row[0])
    def get_menu(self, restaurant_id):
        return [build_menu_item(r) for r in self.context.fetch_all(MENU_ITEM_SELECT + " WHERE RestaurantID = ? ORDER BY ItemID", (restaurant_id,))]
