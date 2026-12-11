from datetime import datetime
from exception.food_express_errors import DeliveryTimeoutError
from util.property_util import PropertyUtil
class DeliveryMonitorService:
    def __init__(self, order_service, max_minutes=None):
        self.order_service = order_service
        self.max_minutes = max_minutes if max_minutes is not None else PropertyUtil.get_int("max_delivery_minutes", 60)
    def check_order(self, order, now=None):
        now = now or datetime.now()
        waited = (now - order.order_date).total_seconds() / 60
        if order.is_active() and waited > self.max_minutes:
            raise DeliveryTimeoutError(f"Order {order.order_id} is undelivered after {int(waited)} minutes (limit {self.max_minutes})")
        return True
    def check_timeouts(self, now=None):
        escalations = []
        for order in self.order_service.get_all_orders():
            try:
                self.check_order(order, now)
            except DeliveryTimeoutError as e:
                escalations.append(f"{e} - escalated to dispatcher")
        return escalations
