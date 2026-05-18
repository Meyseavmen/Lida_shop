from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
from .models import Product, Cart, CartItem, Order, OrderItem, CATEGORY_CHOICES, Wishlist, Review
from .forms import RegisterForm, ContactForm, OrderForm


def home(request):
    featured = Product.objects.filter(is_featured=True)[:8]
    if not featured.exists():
        featured = Product.objects.all()[:8]
    latest = Product.objects.all().order_by('-created_at')[:4]
    
    # Pre-fetch wishlist for user if logged in
    user_wishlist = []
    if request.user.is_authenticated:
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        user_wishlist = wishlist.products.values_list('id', flat=True)

    return render(request, 'home.html', {
        'featured': featured,
        'latest': latest,
        'user_wishlist': user_wishlist,
    })


def shop_list(request):
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    sort = request.GET.get('sort', '')

    products = Product.objects.all()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    if category:
        products = products.filter(category=category)
    
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')

    user_wishlist = []
    if request.user.is_authenticated:
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        user_wishlist = wishlist.products.values_list('id', flat=True)

    return render(request, 'shop.html', {
        'products': products,
        'query': query,
        'category': category,
        'sort': sort,
        'categories': CATEGORY_CHOICES,
        'product_count': products.count(),
        'user_wishlist': user_wishlist,
    })


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    related = Product.objects.filter(category=product.category).exclude(pk=pk)[:4]
    
    if request.method == 'POST' and request.user.is_authenticated:
        rating = request.POST.get('rating')
        comment = request.POST.get('comment')
        if rating and comment:
            Review.objects.create(
                product=product,
                user=request.user,
                rating=rating,
                comment=comment
            )
            messages.success(request, "Review submitted successfully.")
            return redirect('product_detail', pk=pk)

    user_in_wishlist = False
    if request.user.is_authenticated:
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        user_in_wishlist = wishlist.products.filter(id=product.id).exists()

    return render(request, 'product_detail.html', {
        'product': product,
        'related': related,
        'user_in_wishlist': user_in_wishlist,
    })


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    if wishlist.products.filter(id=product.id).exists():
        wishlist.products.remove(product)
        messages.info(request, f'Removed "{product.name}" from wishlist.')
    else:
        wishlist.products.add(product)
        messages.success(request, f'Added "{product.name}" to wishlist.')
    
    return redirect(request.META.get('HTTP_REFERER', 'home'))


@login_required
def wishlist_view(request):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    return render(request, 'wishlist.html', {'wishlist': wishlist})


@login_required
def profile_view(request):
    orders = Order.objects.filter(user=request.user)
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    return render(request, 'auth/profile.html', {
        'orders': orders,
        'wishlist_count': wishlist.products.count()
    })


def _get_user_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@login_required
def cart_view(request):
    cart = _get_user_cart(request.user)
    return render(request, 'cart.html', {'cart': cart})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    size = request.POST.get('size') if request.method == 'POST' else request.GET.get('size')

    if product.stock < 1:
        messages.error(request, f'Sorry, "{product.name}" is currently out of stock.')
        return redirect('product_detail', pk=product_id)

    # Validate size if product has sizes
    if product.has_sizes and not size:
        messages.warning(request, 'Please select a size before adding to cart.')
        return redirect('product_detail', pk=product_id)

    cart = _get_user_cart(request.user)

    # Check if item with same product and size already exists
    item = CartItem.objects.filter(cart=cart, product=product, selected_size=size).first()

    if item:
        if item.quantity + 1 > product.stock:
            messages.warning(request, f'Only {product.stock} units available.')
        else:
            item.quantity += 1
            item.save()
            messages.success(request, f'Added another "{product.name}" to cart.')
    else:
        CartItem.objects.create(cart=cart, product=product, quantity=1, selected_size=size)
        messages.success(request, f'Added "{product.name}" to your cart.')

    return redirect('cart')

@login_required
def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    action = request.GET.get('action')
    
    if action == 'inc':
        if item.quantity + 1 > item.product.stock:
            messages.warning(request, f'Maximum stock reached for "{item.product.name}".')
        else:
            item.quantity += 1
            item.save()
            messages.info(request, 'Quantity increased.')
    elif action == 'dec':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
            messages.info(request, 'Quantity decreased.')
        else:
            item.delete()
            messages.info(request, 'Item removed from cart.')
            return redirect('cart')
            
    return redirect('cart')


@login_required
def remove_cart_item(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    name = item.product.name
    item.delete()
    messages.warning(request, f'Removed "{name}" from cart.')
    return redirect('cart')


from django.http import JsonResponse
from .payway import check_aba_transaction, generate_aba_qr, send_telegram_alert

@login_required
def checkout(request):
    cart = _get_user_cart(request.user)
    if not cart.items.exists():
        messages.warning(request, "Your cart is empty.")
        return redirect('shop')
    
    # Pre-check stock for all items
    for item in cart.items.all():
        if item.quantity > item.product.stock:
            messages.error(request, f'Sorry, only {item.product.stock} units of "{item.product.name}" are available. Please update your cart.')
            return redirect('cart')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_price = cart.total_price()
            order.status = 'pending'
            order.save()
            
            for item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    product_name=item.product.name,
                    price=item.product.price,
                    quantity=item.quantity,
                    selected_size=item.selected_size
                )
                # Decrement stock
                item.product.stock -= item.quantity
                item.product.save()
            
            cart.items.all().delete()
            
            if order.payment_method == 'aba':
                # Professional QR Generation
                res = generate_aba_qr(order)
                
                return render(request, 'payment_waiting.html', {
                    'order': order,
                    'qr_data': res.get('qr_image') if res['success'] else None,
                    'qr_string': res.get('qr_string') if res['success'] else None,
                    'error_msg': res.get('error') if not res['success'] else None
                })
            
            messages.success(request, "Order placed successfully. Pay on delivery.")
            return redirect('order_success', order_id=order.id)
    else:
        form = OrderForm(initial={
            'full_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            'email': request.user.email
        })
    
    return render(request, 'checkout.html', {'cart': cart, 'form': form})

@login_required
def check_payment_status(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    if order.status == 'paid':
        return JsonResponse({'status': 'paid'})
    
    # Verify with ABA API
    result = check_aba_transaction(order)
    if result.get('is_paid'):
        order.status = 'paid'
        order.save()
        
        # Professional Telegram Notification
        send_telegram_alert(order)
        
        return JsonResponse({'status': 'paid'})
    
    return JsonResponse({'status': 'pending', 'description': result.get('description')})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_success.html', {'order': order})


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'order_list.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'order_detail.html', {'order': order})


def about(request):
    return render(request, 'about.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            messages.success(request, 'Thank you! We will get back to you soon.')
            return redirect('contact')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome to Check Lida Shop, {user.username}! Your account has been created.')
            return redirect('home')
        else:
            messages.error(request, 'Registration failed. Please check the form.')
    else:
        form = RegisterForm()
    return render(request, 'auth/register.html', {'form': form})
