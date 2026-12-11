from dao.customer_service import CustomerService
from dao.restaurant_service import RestaurantService
from dao.menu_item_service import MenuItemService
from dao.rider_service import RiderService
from dao.order_service import OrderService
from dao.order_item_service import OrderItemService
from dao.dispatch_service import DispatchService
from dao.delivery_monitor_service import DeliveryMonitorService
from dao.report_generator import ReportGenerator
from exception.food_express_errors import *
from main import concurrency_demo
from util.db_connection import DBConnection
from util.property_util import PropertyUtil
ENTITIES = {
    "1": ("Customer", "customer", "customers", "customer_id", [("first_name", "First name", "text"), ("last_name", "Last name", "text"), ("phone", "Phone", "text"), ("address", "Address", "text")]),
    "2": ("Restaurant", "restaurant", "restaurants", "restaurant_id", [("name", "Name", "text"), ("cuisine", "Cuisine", "text"), ("city", "City", "text"), ("capacity_per_hour", "Capacity per hour", "int")]),
    "3": ("Menu item", "menu_item", "menu_items", "item_id", [("restaurant_id", "Restaurant ID", "int"), ("item_name", "Item name", "text"), ("price", "Price", "float")]),
    "4": ("Rider", "rider", "riders", "rider_id", [("first_name", "First name", "text"), ("last_name", "Last name", "text"), ("vehicle_type", "Vehicle type", "text"), ("status", "Status (Available/Busy/Offline)", "text")]),
    "5": ("Order", "order", "orders", "order_id", [("customer_id", "Customer ID", "int"), ("restaurant_id", "Restaurant ID", "int"), ("rider_id", "Rider ID (0 for none)", "opt_int"), ("status", "Status", "opt_text"), ("total_amount", "Total amount", "opt_float")]),
    "6": ("Order item", "order_item", "order_items", "order_item_id", [("order_id", "Order ID", "int"), ("item_id", "Item ID", "int"), ("quantity", "Quantity", "int")]),
}
def ask(prompt):
    return input(prompt).strip()
def convert(kind, text):
    if kind in ("int", "opt_int"):
        return int(text)
    if kind in ("float", "opt_float"):
        return float(text)
    return text
def ask_value(kind, label):
    while True:
        text = ask(f"{label}: ")
        if text == "" and kind.startswith("opt"):
            return None
        try:
            return convert(kind, text)
        except ValueError:
            print("  Please enter a valid value")
def ask_int(label, default=None):
    while True:
        text = ask(f"{label}" + (f" [{default}]" if default is not None else "") + ": ")
        if text == "" and default is not None:
            return default
        try:
            return int(text)
        except ValueError:
            print("  Please enter a whole number")
def ask_float(label):
    while True:
        try:
            return float(ask(f"{label}: "))
        except ValueError:
            print("  Please enter a number")
def pick_menu(title, options):
    print(f"\n--- {title} ---")
    for key, text in options:
        print(f"  {key}. {text}")
    return ask("Choose: ")
class MainModule:
    def __init__(self):
        self.customers = CustomerService()
        self.restaurants = RestaurantService()
        self.menu_items = MenuItemService()
        self.riders = RiderService()
        self.order_items = OrderItemService()
        self.orders = OrderService(self.customers, self.restaurants, self.menu_items, self.riders)
        self.dispatch = DispatchService(self.orders, self.riders)
        self.monitor = DeliveryMonitorService(self.orders)
        self.reports = ReportGenerator()
        self.services = {"customer": self.customers, "restaurant": self.restaurants, "menu_item": self.menu_items, "rider": self.riders, "order": self.orders, "order_item": self.order_items}
    def safe(self, action):
        try:
            action()
        except EmptyOrderError as e:
            print(f"Order rejected, nothing was saved: {e}")
        except RestaurantAtCapacityError as e:
            print(f"Customer notified of a delay: {e}")
        except RiderUnavailableError as e:
            print(f"Dispatcher alert: {e}")
        except InvalidMenuItemError as e:
            print(f"Order rejected, nothing was saved: {e}")
        except OrderNotFoundError as e:
            print(f"Not found: {e}")
        except PaymentDeclinedError as e:
            print(f"Payment declined, order is held as PendingPayment: {e}")
        except DeliveryTimeoutError as e:
            print(f"Escalated to dispatcher: {e}")
        except DataAccessError as e:
            print(f"Database problem: {e}")
        except ValueError as e:
            print(f"Invalid input: {e}")
        except Exception as e:
            print(f"Unexpected error ({type(e).__name__}): {e}")
    def crud_menu(self, choice):
        title, key, plural, id_name, fields = ENTITIES[choice]
        service = self.services[key]
        while True:
            c = pick_menu(f"{title} operations", [("1", f"Get {title.lower()} by ID"), ("2", f"Get all {plural.replace('_', ' ')}"), ("3", f"Add {title.lower()}"), ("4", f"Update {title.lower()}"), ("5", f"Delete {title.lower()}"), ("0", "Back")])
            if c == "0":
                return
            if c == "1":
                self.safe(lambda: self.show_one(service, key, title))
            elif c == "2":
                self.safe(lambda: self.show_all(service, plural))
            elif c == "3":
                self.safe(lambda: self.add_one(service, key, fields, id_name))
            elif c == "4":
                self.safe(lambda: self.update_one(service, key, fields, id_name))
            elif c == "5":
                self.safe(lambda: self.delete_one(service, key, title))
            else:
                print("Invalid choice")
    def show_one(self, service, key, title):
        found = getattr(service, f"get_{key}_by_id")(ask_int(f"{title} ID"))
        print(found if found is not None else "No record found")
    def show_all(self, service, plural):
        rows = getattr(service, f"get_all_{plural}")()
        for r in rows:
            print(r)
        print(f"{len(rows)} record(s)")
    def add_one(self, service, key, fields, id_name):
        data = {}
        for name, label, kind in fields:
            value = ask_value(kind, label)
            if value is not None:
                data[name] = value
        print(f"Added successfully, new ID = {getattr(service, f'add_{key}')(data)}")
    def update_one(self, service, key, fields, id_name):
        record_id = ask_int("ID to update")
        current = getattr(service, f"get_{key}_by_id")(record_id)
        if current is None:
            print("No record found")
            return
        old = current.to_dict()
        data = {id_name: record_id}
        for name, label, kind in fields:
            text = ask(f"{label} [{old.get(name)}] (Enter to keep): ")
            if text != "":
                try:
                    data[name] = convert(kind, text)
                except ValueError:
                    print("  Invalid value, keeping the old one")
        print("Updated successfully" if getattr(service, f"update_{key}")(data) else "Nothing updated")
    def delete_one(self, service, key, title):
        record_id = ask_int(f"{title} ID to delete")
        print("Deleted successfully" if getattr(service, f"delete_{key}")(record_id) else "Nothing deleted, ID not found")
    def parse_items(self, text):
        items = []
        for part in text.split(","):
            item_id, quantity = part.strip().split(":")
            items.append((int(item_id), int(quantity)))
        return items
    def domain_menu(self):
        options = [("1", "Place order"), ("2", "Checkout (pay for order)"), ("3", "Assign rider to order (manual)"), ("4", "Auto-assign nearest available rider"), ("5", "Mark order delivered"), ("6", "Calculate order total"), ("7", "Restaurant queue and capacity"), ("8", "Update menu item price"), ("9", "Customer order history"), ("10", "Order item subtotal"), ("11", "Check delivery timeouts"), ("12", "Change rider status"), ("0", "Back")]
        actions = {"1": self.place_order, "2": self.checkout, "3": self.assign_rider, "4": self.auto_assign, "5": self.mark_delivered, "6": self.calculate_total, "7": self.queue_info, "8": self.update_price, "9": self.order_history, "10": self.subtotal, "11": self.timeouts, "12": self.rider_status}
        while True:
            c = pick_menu("Domain operations", options)
            if c == "0":
                return
            if c in actions:
                self.safe(actions[c])
            else:
                print("Invalid choice")
    def place_order(self):
        customer_id = ask_int("Customer ID")
        restaurant_id = ask_int("Restaurant ID")
        text = ask("Items as itemId:qty,itemId:qty (blank for none): ")
        try:
            items = self.parse_items(text) if text else []
        except ValueError:
            raise ValueError("Items must look like 1:2,3:1")
        order = self.orders.place_order(customer_id, restaurant_id, items)
        print(f"Order {order.order_id} placed, total Rs.{order.total_amount:.2f}, status Placed")
    def checkout(self):
        order_id = ask_int("Order ID")
        self.orders.checkout(order_id, ask("Card number (16 digits): "))
        print(f"Payment accepted, order {order_id} is now Confirmed")
    def assign_rider(self):
        order_id = ask_int("Order ID")
        rider_id = ask_int("Rider ID")
        self.dispatch.assign_rider(order_id, rider_id)
        print(f"Order {order_id} assigned to rider {rider_id}, rider is now Busy")
    def auto_assign(self):
        rider = self.dispatch.auto_assign(ask_int("Order ID"))
        print(f"Assigned to nearest available rider: {rider.get_full_name()}")
    def mark_delivered(self):
        order_id = ask_int("Order ID")
        self.orders.mark_delivered(order_id)
        print(f"Order {order_id} delivered, rider is Available again")
    def calculate_total(self):
        print(f"Total = Rs.{self.orders.calculate_total(ask_int('Order ID')):.2f}")
    def queue_info(self):
        restaurant_id = ask_int("Restaurant ID")
        r = self.restaurants.get_restaurant_by_id(restaurant_id)
        if r is None:
            print("No record found")
            return
        print(f"{r.name}: queue {r.current_queue_size} of {r.capacity_per_hour} per hour, at capacity: {self.restaurants.is_at_capacity(restaurant_id)}")
        for m in r.menu:
            print("  ", m)
    def update_price(self):
        item_id = ask_int("Menu item ID")
        print("Price updated" if self.menu_items.update_price(item_id, ask_float("New price")) else "No record found")
    def order_history(self):
        orders = self.customers.get_order_history(ask_int("Customer ID"))
        for o in orders:
            print(o)
        print(f"{len(orders)} order(s)")
    def subtotal(self):
        value = self.order_items.get_subtotal(ask_int("Order item ID"))
        print("No record found" if value is None else f"Subtotal = Rs.{value:.2f}")
    def timeouts(self):
        found = self.monitor.check_timeouts()
        for line in found:
            print(line)
        print(f"{len(found)} order(s) past the {self.monitor.max_minutes} minute window")
    def rider_status(self):
        rider_id = ask_int("Rider ID")
        status = ask("New status (Available/Busy/Offline): ")
        print("Status changed" if self.riders.update_status(rider_id, status) else "No record found")
    def reports_menu(self):
        options = [("1", "Top selling items"), ("2", "Busiest restaurants"), ("3", "Average delivery time by restaurant"), ("4", "Idle riders"), ("5", "Revenue by restaurant"), ("6", "Frequent customers"), ("0", "Back")]
        actions = {"1": self.report_top_items, "2": self.report_busiest, "3": self.report_delivery, "4": self.report_idle, "5": self.report_revenue, "6": self.report_frequent}
        while True:
            c = pick_menu("Reports", options)
            if c == "0":
                return
            if c in actions:
                self.safe(actions[c])
            else:
                print("Invalid choice")
    def report_top_items(self):
        for i, (name, qty) in enumerate(self.reports.get_top_selling_items(self.order_items.get_all_order_items(), ask_int("How many (top N)", 5)), 1):
            print(f"  {i}. {name:<25}{qty} sold")
    def report_busiest(self):
        for i, (name, count) in enumerate(self.reports.get_busiest_restaurants(self.orders.get_all_orders(), ask_int("How many (top N)", 5)), 1):
            print(f"  {i}. {name:<27}{count} orders")
    def report_delivery(self):
        result = self.reports.get_average_delivery_time_by_restaurant(self.orders.get_all_orders())
        for name, minutes in result.items():
            print(f"  {name:<27}" + (f"{minutes} min" if minutes else "no delivered orders tracked in this session"))
        print("  (delivery times are measured from deliveries marked in this session, since the schema stores no delivered time)")
    def report_idle(self):
        limit = ask_int("Idle threshold in minutes", PropertyUtil.get_int("idle_minutes", 30))
        found = self.reports.get_idle_riders(self.riders.get_all_riders(), limit)
        for r in found:
            print(f"  {r}  (available since {r.available_since:%H:%M:%S})")
        print(f"{len(found)} idle rider(s)")
    def report_revenue(self):
        orders = [o for o in self.orders.get_all_orders() if o.status != "Cancelled"]
        for name, total in self.reports.get_revenue_by_restaurant(orders).items():
            print(f"  {name:<27}Rs.{total:.2f}")
    def report_frequent(self):
        found = self.reports.get_frequent_customers(self.orders.get_all_orders(), ask_int("More than how many orders", 5))
        for name, count in found:
            print(f"  {name:<25}{count} orders")
        print(f"{len(found)} customer(s)")
    def concurrency_menu(self):
        options = [("1", "Parallel rider matching"), ("2", "Multi-restaurant order fan-out"), ("3", "Delivery ETA recalculation"), ("4", "Dashboard load"), ("0", "Back")]
        actions = {"1": self.demo_matching, "2": self.demo_fan_out, "3": self.demo_eta, "4": self.demo_dashboard}
        while True:
            c = pick_menu("Concurrency demonstrations", options)
            if c == "0":
                return
            if c in actions:
                self.safe(actions[c])
            else:
                print("Invalid choice")
    def demo_matching(self):
        order = self.orders.get_order_by_id(ask_int("Order ID needing a rider"))
        best = concurrency_demo.parallel_rider_matching(order, self.riders.get_all_riders())["best"]
        print("No eligible rider found" if best is None else f"Best match: {best[0].get_full_name()} at {best[1]} km")
    def demo_fan_out(self):
        customer_id = ask_int("Customer ID")
        print("Cart lines as restaurantId:itemId:qty, comma separated, for example 1:2:1,2:7:2 (this saves real orders)")
        cart = []
        try:
            for part in ask("Cart: ").split(","):
                r, i, q = part.strip().split(":")
                cart.append((int(r), int(i), int(q)))
        except ValueError:
            raise ValueError("Cart must look like 1:2:1,2:7:2")
        for restaurant_id, ok, message in concurrency_demo.multi_restaurant_fan_out(self.orders, customer_id, cart)["results"]:
            print(f"  Restaurant {restaurant_id}: {'CONFIRMED' if ok else 'REJECTED'} - {message}")
    def demo_eta(self):
        orders = self.orders.get_all_orders()
        history = {n: m for n, m in self.reports.get_average_delivery_time_by_restaurant(orders).items() if m > 0}
        rounds = concurrency_demo.recalculate_etas(orders, history, 2, 1.0)
        for order_id, eta in list(rounds[-1].items())[:10]:
            print(f"  Order {order_id}: ETA {eta} min")
        print(f"  ({len(rounds[-1])} active order(s) recalculated)")
    def demo_dashboard(self):
        restaurant_id = ask_int("Restaurant ID")
        data = concurrency_demo.dashboard_load(restaurant_id, self.orders.get_all_orders(), self.riders.get_all_riders())
        print(f"  Queue: {data['queue']} | Active riders: {data['active_riders']} | Today's revenue: Rs.{data['revenue_today']:.2f}")
    def main(self):
        actions = {"1": lambda: self.crud_menu("1"), "2": lambda: self.crud_menu("2"), "3": lambda: self.crud_menu("3"), "4": lambda: self.crud_menu("4"), "5": lambda: self.crud_menu("5"), "6": lambda: self.crud_menu("6"), "7": self.domain_menu, "8": self.reports_menu, "9": self.concurrency_menu}
        options = [("1", "Customer operations"), ("2", "Restaurant operations"), ("3", "Menu item operations"), ("4", "Rider operations"), ("5", "Order operations"), ("6", "Order item operations"), ("7", "Domain operations"), ("8", "Reports"), ("9", "Concurrency demonstrations"), ("0", "Exit")]
        print("========== FoodExpress - Food Delivery Platform ==========")
        try:
            while True:
                c = pick_menu("Main menu", options)
                if c == "0":
                    break
                if c in actions:
                    actions[c]()
                else:
                    print("Invalid choice, please pick a number from the menu")
        except (EOFError, KeyboardInterrupt):
            print()
        finally:
            DBConnection.close_connection()
        print("Goodbye from FoodExpress")
def start():
    try:
        module = MainModule()
    except (DataAccessError, FileNotFoundError) as e:
        print(f"Could not start FoodExpress: {e}")
        print("Check db.properties, that SQL Server is running and that the database scripts were executed.")
        return
    module.main()
if __name__ == "__main__":
    start()
