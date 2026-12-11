from entity.order import Order
from entity.order_item import OrderItem
from exception.food_express_errors import EmptyOrderError, RestaurantAtCapacityError, InvalidMenuItemError
def prepare_order(customer_service, restaurant_service, menu_item_service, customer_id, restaurant_id, items):
    if not items:
        raise EmptyOrderError("An order must contain at least one item")
    customer = customer_service.get_customer_by_id(customer_id)
    if customer is None:
        raise ValueError(f"Customer {customer_id} does not exist")
    restaurant = restaurant_service.get_restaurant_by_id(restaurant_id)
    if restaurant is None:
        raise ValueError(f"Restaurant {restaurant_id} does not exist")
    if restaurant_service.is_at_capacity(restaurant_id):
        raise RestaurantAtCapacityError(f"{restaurant.name} has reached its hourly capacity, the order will be delayed")
    order_items = []
    for item_id, quantity in items:
        menu_item = menu_item_service.get_menu_item_by_id(item_id)
        if menu_item is None or menu_item.restaurant_id != restaurant_id:
            raise InvalidMenuItemError(f"Item {item_id} does not belong to restaurant {restaurant.name}")
        order_items.append(OrderItem(0, menu_item, quantity))
    order = Order(0, customer, restaurant, order_items)
    order.calculate_total()
    return order
