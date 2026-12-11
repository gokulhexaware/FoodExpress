from entity.location import Location
from exception.food_express_errors import RiderUnavailableError
class DispatchService:
    def __init__(self, order_service, rider_service):
        self.order_service = order_service
        self.rider_service = rider_service
    def assign_rider(self, order_id, rider_id):
        return self.order_service.assign_rider(order_id, rider_id)
    def auto_assign(self, order_id):
        order = self.order_service.get_order_by_id(order_id)
        spot = Location.for_id(order.restaurant.restaurant_id)
        riders = sorted(self.rider_service.get_all_riders(), key=lambda r: Location.for_id(r.rider_id).distance_km(spot))
        for rider in riders:
            try:
                self.order_service.assign_rider(order_id, rider.rider_id)
                return rider
            except RiderUnavailableError:
                continue
        raise RiderUnavailableError(f"No rider could be assigned to order {order_id}")
