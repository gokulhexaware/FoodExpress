class FoodExpressError(Exception):
    pass
class EmptyOrderError(FoodExpressError):
    pass
class RestaurantAtCapacityError(FoodExpressError):
    pass
class RiderUnavailableError(FoodExpressError):
    pass
class InvalidMenuItemError(FoodExpressError):
    pass
class OrderNotFoundError(FoodExpressError):
    pass
class PaymentDeclinedError(FoodExpressError):
    pass
class DeliveryTimeoutError(FoodExpressError):
    pass
class DataAccessError(FoodExpressError):
    pass
