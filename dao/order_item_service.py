from dao.i_order_item_service import IOrderItemService
from dao.database_context import DatabaseContext
from dao.row_mappers import ORDER_ITEM_SELECT, build_order_item
from entity.order_item import OrderItem
from exception.food_express_errors import InvalidMenuItemError
from util.db_connection import DBConnection
RECALC_SQL = ("UPDATE [Order] SET TotalAmount = (SELECT COALESCE(SUM(oi.Quantity * m.Price), 0) FROM OrderItem oi "
              "JOIN MenuItem m ON m.ItemID = oi.ItemID WHERE oi.OrderID = ?) WHERE OrderID = ?")
class OrderItemService(IOrderItemService):
    connection = None
    def __init__(self, context=None):
        if context is None:
            OrderItemService.connection = DBConnection.get_connection()
            context = DatabaseContext(OrderItemService.connection)
        self.context = context
    def get_order_item_by_id(self, order_item_id):
        row = self.context.fetch_one(ORDER_ITEM_SELECT + " WHERE oi.OrderItemID = ?", (order_item_id,))
        return build_order_item(row) if row else None
    def get_all_order_items(self):
        return [build_order_item(r) for r in self.context.fetch_all(ORDER_ITEM_SELECT + " ORDER BY oi.OrderItemID")]
    def check_item_belongs(self, order_id, item_id):
        row = self.context.fetch_one("SELECT o.RestaurantID, m.RestaurantID FROM [Order] o, MenuItem m WHERE o.OrderID = ? AND m.ItemID = ?", (order_id, item_id))
        if row is None:
            raise ValueError(f"Order {order_id} or item {item_id} does not exist")
        if row[0] != row[1]:
            raise InvalidMenuItemError(f"Item {item_id} does not belong to the restaurant of order {order_id}")
    def add_order_item(self, order_item_data):
        oi = OrderItem.from_dict(order_item_data)
        self.check_item_belongs(oi.order_id, oi.menu_item.item_id)
        sql = "INSERT INTO OrderItem (OrderID, ItemID, Quantity) OUTPUT INSERTED.OrderItemID VALUES (?, ?, ?)"
        def work(c):
            new_id = c.insert(sql, (oi.order_id, oi.menu_item.item_id, oi.quantity))
            c.execute(RECALC_SQL, (oi.order_id, oi.order_id))
            return new_id
        return self.context.run_in_transaction(work)
    def update_order_item(self, order_item_data):
        old = self.get_order_item_by_id(order_item_data["order_item_id"])
        if old is None:
            return False
        oi = OrderItem.from_dict({**old.to_dict(), **order_item_data})
        self.check_item_belongs(old.order_id, oi.menu_item.item_id)
        def work(c):
            n = c.execute("UPDATE OrderItem SET ItemID = ?, Quantity = ? WHERE OrderItemID = ?", (oi.menu_item.item_id, oi.quantity, oi.order_item_id))
            c.execute(RECALC_SQL, (old.order_id, old.order_id))
            return n
        return self.context.run_in_transaction(work) > 0
    def delete_order_item(self, order_item_id):
        old = self.get_order_item_by_id(order_item_id)
        if old is None:
            return False
        def work(c):
            n = c.execute("DELETE FROM OrderItem WHERE OrderItemID = ?", (order_item_id,))
            c.execute(RECALC_SQL, (old.order_id, old.order_id))
            return n
        return self.context.run_in_transaction(work) > 0
    def get_subtotal(self, order_item_id):
        item = self.get_order_item_by_id(order_item_id)
        return item.subtotal() if item else None
    def get_items_by_order(self, order_id):
        return [build_order_item(r) for r in self.context.fetch_all(ORDER_ITEM_SELECT + " WHERE oi.OrderID = ? ORDER BY oi.OrderItemID", (order_id,))]
