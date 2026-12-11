from dao.i_menu_item_service import IMenuItemService
from dao.database_context import DatabaseContext
from dao.row_mappers import MENU_ITEM_SELECT, build_menu_item
from entity.menu_item import MenuItem
from util.db_connection import DBConnection
class MenuItemService(IMenuItemService):
    connection = None
    def __init__(self, context=None):
        if context is None:
            MenuItemService.connection = DBConnection.get_connection()
            context = DatabaseContext(MenuItemService.connection)
        self.context = context
    def get_menu_item_by_id(self, menu_item_id):
        row = self.context.fetch_one(MENU_ITEM_SELECT + " WHERE ItemID = ?", (menu_item_id,))
        return build_menu_item(row) if row else None
    def get_all_menu_items(self):
        return [build_menu_item(r) for r in self.context.fetch_all(MENU_ITEM_SELECT + " ORDER BY ItemID")]
    def add_menu_item(self, menu_item_data):
        m = MenuItem.from_dict(menu_item_data)
        sql = "INSERT INTO MenuItem (RestaurantID, ItemName, Price) OUTPUT INSERTED.ItemID VALUES (?, ?, ?)"
        return self.context.run_in_transaction(lambda x: x.insert(sql, (m.restaurant_id, m.item_name, m.price)))
    def update_menu_item(self, menu_item_data):
        old = self.get_menu_item_by_id(menu_item_data["item_id"])
        if old is None:
            return False
        m = MenuItem.from_dict({**old.to_dict(), **menu_item_data})
        sql = "UPDATE MenuItem SET RestaurantID = ?, ItemName = ?, Price = ? WHERE ItemID = ?"
        return self.context.run_in_transaction(lambda x: x.execute(sql, (m.restaurant_id, m.item_name, m.price, m.item_id))) > 0
    def delete_menu_item(self, menu_item_id):
        return self.context.run_in_transaction(lambda x: x.execute("DELETE FROM MenuItem WHERE ItemID = ?", (menu_item_id,))) > 0
    def update_price(self, menu_item_id, new_price):
        item = self.get_menu_item_by_id(menu_item_id)
        if item is None:
            return False
        item.update_price(new_price)
        return self.context.run_in_transaction(lambda x: x.execute("UPDATE MenuItem SET Price = ? WHERE ItemID = ?", (item.price, menu_item_id))) > 0
    def get_items_by_restaurant(self, restaurant_id):
        return [build_menu_item(r) for r in self.context.fetch_all(MENU_ITEM_SELECT + " WHERE RestaurantID = ? ORDER BY ItemID", (restaurant_id,))]
