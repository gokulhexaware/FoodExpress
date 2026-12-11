from entity.customer import Customer
from entity.rider import Rider
from entity.restaurant import Restaurant
from entity.menu_item import MenuItem
from entity.order import Order
from entity.order_item import OrderItem
from exception.food_express_errors import FoodExpressError
def attempt(title, action):
    try:
        action()
        print(f"  OK   {title}")
    except (FoodExpressError, ValueError) as e:
        print(f"  RULE {title} -> {type(e).__name__}: {e}")
def main():
    print("=== Sprint 2 : FoodExpress domain model demo (no database) ===")
    dhoni = Customer(1, "Mahendra", "Dhoni", "9840010000", "10 Marina Road, Chennai")
    kohli = Customer(2, "Virat", "Kohli", "9840010137", "13 Anna Nagar, Chennai")
    bumrah = Rider(1, "Jasprit", "Bumrah", "9000000001", "Bike", "Available")
    jadeja = Rider(2, "Ravindra", "Jadeja", "9000000002", "Scooter", "Busy")
    print("\n-- Runtime polymorphism: one loop, each subtype answers differently --")
    for person in [dhoni, kohli, bumrah, jadeja]:
        print(" ", person.get_role(), "|", person.describe())
    biryani = Restaurant(1, "Chepauk Biryani House", "Biryani", "Chennai", 2)
    chicken = MenuItem(1, "Chicken Biryani", 220, 1)
    raita = MenuItem(2, "Raita", 40, 1)
    biryani.add_menu_item(chicken)
    biryani.add_menu_item(raita)
    print("\n-- Composition: restaurant has a menu --")
    for item in biryani.menu:
        print(" ", item)
    order = Order(1, dhoni, biryani, [OrderItem(1, chicken, 2), OrderItem(2, raita, 1)])
    dhoni.place_order(order)
    print("\n-- Order total and subtotals --")
    for i in order.items:
        print(" ", i)
    print("  Total = Rs.", order.calculate_total(), "| Dhoni order history size =", len(dhoni.order_history))
    print("\n-- Business rules --")
    attempt("Blank phone for a customer", lambda: Customer(3, "Rohit", "Sharma", "  ", "Mumbai"))
    attempt("Negative menu price", lambda: chicken.update_price(-5))
    attempt("Update price to 230", lambda: chicken.update_price(230))
    attempt("Order item quantity zero", lambda: OrderItem(9, chicken, 0))
    attempt("Order with zero items", lambda: Order(2, kohli, biryani, []))
    attempt("Queue larger than capacity", lambda: setattr(biryani, "current_queue_size", 5))
    attempt("Assign order to BUSY rider Jadeja", lambda: order.assign_rider(jadeja))
    attempt("Assign order to AVAILABLE rider Bumrah", lambda: order.assign_rider(bumrah))
    print("  Bumrah status now:", bumrah.status, "| Order status:", order.status)
    attempt("Bumrah accepts a second order while BUSY", lambda: bumrah.accept_order(order))
    attempt("Restaurant accepts order 1", lambda: biryani.accept_order(order))
    attempt("Restaurant accepts order 2", lambda: biryani.accept_order(order))
    attempt("Restaurant accepts order 3 (capacity is 2)", lambda: biryani.accept_order(order))
    print("  Restaurant at capacity:", biryani.is_at_capacity())
    attempt("Complete delivery", bumrah.complete_delivery)
    print("  Bumrah status now:", bumrah.status, "| Order status:", order.status)
if __name__ == "__main__":
    main()
