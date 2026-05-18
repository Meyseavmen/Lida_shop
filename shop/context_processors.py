from .views import _get_user_cart

def cart_count(request):
    """
    Global context processor to provide the total number of items in the 
    user's cart to all templates.
    """
    if request.user.is_authenticated:
        cart = _get_user_cart(request.user)
        # Sum up all quantities in the cart
        total_items = sum(item.quantity for item in cart.items.all())
        return {'cart_count': total_items}
    return {'cart_count': 0}
