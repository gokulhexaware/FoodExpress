from dao.i_customer_service import ICustomerService
from dao.database_context import DatabaseContext
from dao.row_mappers import CUSTOMER_SELECT, ORDER_SELECT, build_customer, build_order
from entity.customer import Customer
from util.db_connection import DBConnection
class CustomerService(ICustomerService):
    connection = None
    def __init__(self, context=None):
        if context is None:
            CustomerService.connection = DBConnection.get_connection()
            context = DatabaseContext(CustomerService.connection)
        self.context = context
    def get_customer_by_id(self, customer_id):
        row = self.context.fetch_one(CUSTOMER_SELECT + " WHERE CustomerID = ?", (customer_id,))
        return build_customer(row) if row else None
    def get_all_customers(self):
        return [build_customer(r) for r in self.context.fetch_all(CUSTOMER_SELECT + " ORDER BY CustomerID")]
    def add_customer(self, customer_data):
        c = Customer.from_dict(customer_data)
        sql = "INSERT INTO Customer (FirstName, LastName, Phone, Address) OUTPUT INSERTED.CustomerID VALUES (?, ?, ?, ?)"
        return self.context.run_in_transaction(lambda x: x.insert(sql, (c.first_name, c.last_name, c.phone, c.address)))
    def update_customer(self, customer_data):
        old = self.get_customer_by_id(customer_data["customer_id"])
        if old is None:
            return False
        c = Customer.from_dict({**old.to_dict(), **customer_data})
        sql = "UPDATE Customer SET FirstName = ?, LastName = ?, Phone = ?, Address = ? WHERE CustomerID = ?"
        return self.context.run_in_transaction(lambda x: x.execute(sql, (c.first_name, c.last_name, c.phone, c.address, c.customer_id))) > 0
    def delete_customer(self, customer_id):
        return self.context.run_in_transaction(lambda x: x.execute("DELETE FROM Customer WHERE CustomerID = ?", (customer_id,))) > 0
    def get_order_history(self, customer_id):
        return [build_order(r) for r in self.context.fetch_all(ORDER_SELECT + " WHERE o.CustomerID = ? ORDER BY o.OrderID", (customer_id,))]
