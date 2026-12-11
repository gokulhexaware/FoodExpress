import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from entity.location import Location
from exception.food_express_errors import FoodExpressError
def stamp():
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]
def parallel_rider_matching(order, riders, delay=0.5, max_km=10.0):
    available = [r for r in riders if r.status == "Available"]
    spot = Location.for_id(order.restaurant.restaurant_id)
    def check(rider):
        time.sleep(delay)
        distance = Location.for_id(rider.rider_id).distance_km(spot)
        return rider, distance, distance <= max_km
    print(f"[{stamp()}] BEFORE: evaluating {len(available)} available riders in parallel")
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max(len(available), 1)) as pool:
        futures = [pool.submit(check, r) for r in available]
        results = [f.result() for f in futures]
    seconds = time.perf_counter() - start
    print(f"[{stamp()}] AFTER: all futures completed in {seconds:.2f}s (one by one it would take about {delay * len(available):.2f}s)")
    eligible = [x for x in results if x[2]]
    best = min(eligible, key=lambda x: x[1]) if eligible else None
    return {"best": best, "results": results, "seconds": seconds}
def multi_restaurant_fan_out(order_service, customer_id, cart, delay=0.5):
    groups = {}
    for restaurant_id, item_id, quantity in cart:
        groups.setdefault(restaurant_id, []).append((item_id, quantity))
    def submit(restaurant_id, items):
        time.sleep(delay)
        try:
            order = order_service.place_order(customer_id, restaurant_id, items)
            return restaurant_id, True, f"order {order.order_id} confirmed, Rs.{order.total_amount:.2f}"
        except (FoodExpressError, ValueError) as e:
            return restaurant_id, False, str(e)
    print(f"[{stamp()}] BEFORE: sending {len(groups)} sub-orders at the same time")
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max(len(groups), 1)) as pool:
        futures = [pool.submit(submit, rid, items) for rid, items in groups.items()]
        results = [f.result() for f in futures]
    seconds = time.perf_counter() - start
    print(f"[{stamp()}] AFTER: all confirmations received in {seconds:.2f}s")
    return {"results": results, "confirmed": len([r for r in results if r[1]]), "seconds": seconds}
def recalculate_etas(orders, history, rounds=2, interval=1.0, delay=0.3, workers=4):
    active = [o for o in orders if o.is_active()]
    def eta(order):
        time.sleep(delay)
        base = history.get(order.restaurant.name) or 30.0
        km = Location.for_id(order.restaurant.restaurant_id).distance_km(Location.for_id(order.customer.customer_id))
        return order.order_id, round(base + km * 2, 1)
    all_rounds = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for n in range(1, rounds + 1):
            print(f"[{stamp()}] BEFORE round {n}: recalculating ETA for {len(active)} active orders with {workers} workers")
            start = time.perf_counter()
            results = [f.result() for f in [pool.submit(eta, o) for o in active]]
            print(f"[{stamp()}] AFTER round {n}: done in {time.perf_counter() - start:.2f}s")
            all_rounds.append(dict(results))
            if n < rounds:
                time.sleep(interval)
    return all_rounds
def dashboard_load(restaurant_id, orders, riders, delay=0.4):
    mine = [o for o in orders if o.restaurant.restaurant_id == restaurant_id]
    def queue():
        time.sleep(delay)
        return len([o for o in mine if o.is_active()])
    def active_riders():
        time.sleep(delay)
        ids = {o.rider.rider_id for o in mine if o.status == "Assigned" and o.rider}
        return [r.get_full_name() for r in riders if r.rider_id in ids]
    def revenue():
        time.sleep(delay)
        today = datetime.now().date()
        return round(sum(o.total_amount for o in mine if o.order_date.date() == today and o.status != "Cancelled"), 2)
    print(f"[{stamp()}] BEFORE: loading dashboard for restaurant {restaurant_id} (3 futures)")
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=3) as pool:
        f1, f2, f3 = pool.submit(queue), pool.submit(active_riders), pool.submit(revenue)
        data = {"queue": f1.result(), "active_riders": f2.result(), "revenue_today": f3.result()}
    data["seconds"] = time.perf_counter() - start
    print(f"[{stamp()}] AFTER: dashboard ready in {data['seconds']:.2f}s")
    return data
