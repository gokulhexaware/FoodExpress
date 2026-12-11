from datetime import datetime
from entity.rider import Rider
from util.property_util import PropertyUtil
class ReportGenerator:
    def get_top_selling_items(self, items, top_n):
        totals = {}
        names = {}
        for i in items:
            key = i.menu_item.item_id
            names[key] = i.menu_item.item_name
            totals[key] = totals.get(key, 0) + i.quantity
        ranked = sorted(((names[k], v) for k, v in totals.items()), key=lambda t: (-t[1], t[0]))
        return ranked[:max(top_n, 0)]
    def get_busiest_restaurants(self, orders, top_n):
        counts = {}
        names = {}
        for o in orders:
            key = o.restaurant.restaurant_id
            names[key] = o.restaurant.name
            counts[key] = counts.get(key, 0) + 1
        ranked = sorted(((names[k], v) for k, v in counts.items()), key=lambda t: (-t[1], t[0]))
        return ranked[:max(top_n, 0)]
    def get_average_delivery_time_by_restaurant(self, orders):
        minutes = {}
        for o in orders:
            minutes.setdefault(o.restaurant.name, [])
            if o.is_delivered() and o.delivered_at is not None:
                minutes[o.restaurant.name].append((o.delivered_at - o.order_date).total_seconds() / 60)
        return {name: round(sum(m) / len(m), 1) if m else 0.0 for name, m in minutes.items()}
    def get_idle_riders(self, riders, idle_minutes=None, now=None):
        limit = idle_minutes if idle_minutes is not None else PropertyUtil.get_int("idle_minutes", 30)
        now = now or datetime.now()
        return [r for r in riders if r.status == Rider.AVAILABLE and r.available_since is not None and (now - r.available_since).total_seconds() / 60 > limit]
    def get_revenue_by_restaurant(self, orders):
        totals = {}
        for o in orders:
            totals[o.restaurant.name] = round(totals.get(o.restaurant.name, 0) + o.total_amount, 2)
        return dict(sorted(totals.items(), key=lambda t: (-t[1], t[0])))
    def get_frequent_customers(self, orders, min_orders):
        counts = {}
        names = {}
        for o in orders:
            key = o.customer.customer_id
            names[key] = o.customer.get_full_name()
            counts[key] = counts.get(key, 0) + 1
        return sorted(((names[k], v) for k, v in counts.items() if v > min_orders), key=lambda t: (-t[1], t[0]))
