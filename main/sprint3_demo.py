from datetime import datetime, timedelta
from dao.memory_services import build_memory_services
from dao.report_generator import ReportGenerator
from dao.dispatch_service import DispatchService
from dao.delivery_monitor_service import DeliveryMonitorService
from exception.food_express_errors import FoodExpressError
from main import concurrency_demo
def attempt(title, action):
    try:
        print(f"  OK   {title} -> {action()}")
    except (FoodExpressError, ValueError) as e:
        print(f"  RULE {title} -> {type(e).__name__}: {e}")
def main():
    print("=== Sprint 3 : services in memory, exceptions, reports, concurrency ===")
    s = build_memory_services()
    names = [("Mahendra", "Dhoni"), ("Virat", "Kohli"), ("Rohit", "Sharma"), ("Shubman", "Gill")]
    for i, (f, l) in enumerate(names):
        s["customer"].add_customer({"first_name": f, "last_name": l, "phone": f"98400{i}0000", "address": f"{i + 1} Marina Road"})
    s["restaurant"].add_restaurant({"name": "Chepauk Biryani House", "cuisine": "Biryani", "city": "Chennai", "capacity_per_hour": 3})
    s["restaurant"].add_restaurant({"name": "Wankhede Wok", "cuisine": "Chinese", "city": "Mumbai", "capacity_per_hour": 1})
    for n, p, r in [("Chicken Biryani", 220, 1), ("Raita", 40, 1), ("Veg Noodles", 150, 2), ("Manchurian", 160, 2)]:
        s["menu_item"].add_menu_item({"item_name": n, "price": p, "restaurant_id": r})
    for f, l, v, st in [("Jasprit", "Bumrah", "Bike", "Available"), ("Ravindra", "Jadeja", "Scooter", "Available"), ("Hardik", "Pandya", "Bike", "Busy"), ("Ashwin", "Ravichandran", "Bicycle", "Offline")]:
        s["rider"].add_rider({"first_name": f, "last_name": l, "vehicle_type": v, "status": st})
    orders, riders, customers = s["order"], s["rider"], s["customer"]
    print("\n-- Custom exceptions thrown from the services --")
    attempt("Place order with zero items", lambda: orders.place_order(1, 1, []))
    attempt("Place valid order (2 biryani + raita)", lambda: orders.place_order(1, 1, [(1, 2), (2, 1)]).total_amount)
    attempt("Order item 3 (noodles) from restaurant 1", lambda: orders.place_order(2, 1, [(3, 1)]))
    attempt("First order at Wankhede Wok", lambda: orders.place_order(2, 2, [(3, 1)]).order_id)
    attempt("Second order at Wankhede Wok (capacity 1)", lambda: orders.place_order(3, 2, [(4, 1)]))
    attempt("Lookup order 99", lambda: orders.get_order_by_id(99))
    attempt("Pay order 1 with a bad card", lambda: orders.checkout(1, "1234"))
    print("   order 1 status:", orders.get_order_by_id(1).status)
    attempt("Pay order 1 with a good card", lambda: orders.checkout(1, "4111 1111 1111 1111"))
    print("   order 1 status:", orders.get_order_by_id(1).status)
    attempt("Assign order 1 to BUSY rider Hardik", lambda: orders.assign_rider(1, 3))
    attempt("Assign order 1 to OFFLINE rider Ashwin", lambda: orders.assign_rider(1, 4))
    dispatch = DispatchService(orders, riders)
    attempt("Dispatcher auto-assigns order 2 (retry on unavailable)", lambda: dispatch.auto_assign(2).get_full_name())
    monitor = DeliveryMonitorService(orders, 60)
    attempt("Timeout check right now", lambda: monitor.check_timeouts())
    print("   Timeout check two hours later:")
    for line in monitor.check_timeouts(datetime.now() + timedelta(hours=2)):
        print("    ", line)
    attempt("Deliver order 2", lambda: orders.mark_delivered(2))
    print("\n-- ReportGenerator on the in-memory data --")
    rg = ReportGenerator()
    all_orders = orders.get_all_orders()
    print("  Top items       :", rg.get_top_selling_items(s["order_item"].get_all_order_items(), 3))
    print("  Busiest         :", rg.get_busiest_restaurants(all_orders, 2))
    print("  Avg delivery min:", rg.get_average_delivery_time_by_restaurant(all_orders))
    print("  Idle riders     :", [r.get_full_name() for r in rg.get_idle_riders(riders.get_all_riders(), 0, datetime.now() + timedelta(minutes=5))])
    print("  Revenue         :", rg.get_revenue_by_restaurant(all_orders))
    print("  Frequent (>0)   :", rg.get_frequent_customers(all_orders, 0))
    print("  Empty list      :", rg.get_top_selling_items([], 3), rg.get_frequent_customers([], 1), rg.get_idle_riders([], 5))
    print("\n-- Concurrency scenarios (before / after timestamps) --")
    print("1) Parallel rider matching")
    order = orders.get_order_by_id(1)
    best = concurrency_demo.parallel_rider_matching(order, riders.get_all_riders(), 0.3)["best"]
    print("   best match:", best[0].get_full_name() if best else None)
    print("2) Multi-restaurant fan-out")
    out = concurrency_demo.multi_restaurant_fan_out(orders, 4, [(1, 1, 1), (1, 2, 2), (2, 4, 1)], 0.3)
    for r in out["results"]:
        print("  ", r)
    print("3) Delivery ETA recalculation")
    concurrency_demo.recalculate_etas(orders.get_all_orders(), {}, 2, 0.5, 0.2)
    print("4) Dashboard load")
    print("  ", concurrency_demo.dashboard_load(1, orders.get_all_orders(), riders.get_all_riders(), 0.3))
if __name__ == "__main__":
    main()
