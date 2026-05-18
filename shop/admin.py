from django.contrib import admin
from django.utils.html import format_html
from .models import Product, Cart, CartItem, Order, OrderItem, Review, Wishlist


# ============================================
# ADMIN SITE CONFIGURATION
# ============================================

admin.site.site_header = 'LIDAA SHOP | BOUTIQUE ADMIN'
admin.site.site_title = 'LIDAA SHOP'
admin.site.index_title = 'Boutique Management'


# ============================================
# INLINE ADMINS
# ============================================

class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ['item_total']
    fields = ['product', 'quantity', 'item_total']

    def item_total(self, obj):
        if obj.pk and obj.product:
            total = float(obj.subtotal())
            return format_html(
                '<strong style="color: #db2777;">${}</strong>', format(total, ".2f")
            )
        return '-'
    item_total.short_description = 'Subtotal'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product_name', 'price', 'quantity', 'item_total']
    fields = ['product_name', 'price', 'quantity', 'item_total']

    def item_total(self, obj):
        if obj and obj.price is not None and obj.quantity is not None:
            total = float(obj.subtotal())
            return format_html(
                '<strong style="color: #db2777;">${}</strong>', format(total, ".2f")
            )
        return "-"
    item_total.short_description = 'Subtotal'


# ============================================
# PRODUCT ADMIN
# ============================================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = [
        'image_preview', 'name', 'category_badge',
        'price_display', 'stock_display', 'is_featured', 'created_at',
    ]
    list_display_links = ['image_preview', 'name']
    list_filter = ['category', 'is_featured', 'has_sizes']
    search_fields = ['name', 'description']
    list_editable = ['is_featured']
    list_per_page = 20
    readonly_fields = ['image_preview_large']

    fieldsets = [
        ('Core Details', {
            'fields': ['name', 'category', 'price', 'stock', 'has_sizes', 'is_featured'],
        }),
        ('Narrative', {
            'fields': ['description'],
        }),
        ('Visual Assets', {
            'fields': ['image', 'image_preview_large'],
        }),
    ]

    def stock_display(self, obj):
        if obj.stock > 10:
            color, bg, label = '#15803d', '#f0fdf4', 'IN STOCK'
        elif obj.stock > 0:
            color, bg, label = '#b45309', '#fffbeb', 'LOW STOCK'
        else:
            color, bg, label = '#be123c', '#fff1f2', 'OUT OF STOCK'
            
        return format_html(
            '<span style="background:{}; color:{}; padding:4px 10px; border-radius:6px; '
            'font-size:10px; font-weight:800; text-transform:uppercase;">{} ({})</span>',
            bg, color, label, obj.stock
        )
    stock_display.short_description = 'Availability'

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width:45px; height:45px; object-fit:cover; '
                'border-radius:10px; border:2px solid #fdf2f8;" />',
                obj.image.url,
            )
        return format_html(
            '<div style="width:45px; height:45px; border-radius:10px; '
            'background:#fdf2f8; display:flex; align-items:center; justify-content:center; '
            'color:#db2777; font-size:14px; font-weight:800;">L</div>'
        )
    image_preview.short_description = ''

    def image_preview_large(self, obj):
        if obj.image:
            return format_html(
                '<div style="margin-bottom: 10px;">'
                '<img src="{}" style="max-width:300px; max-height:300px; object-fit:contain; '
                'border-radius:12px; border:1px solid #e2e8f0; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);" />'
                '</div>',
                obj.image.url,
            )
        return "No image uploaded yet."
    image_preview_large.short_description = 'Current Preview'

    def category_badge(self, obj):
        return format_html(
            '<span style="background:#f9fafb; padding:4px 10px; border-radius:6px; '
            'font-size:11px; font-weight:700; color:#374151; border:1px solid #e5e7eb; text-transform:uppercase;">'
            '{}</span>',
            obj.get_category_display(),
        )
    category_badge.short_description = 'Collection'

    def price_display(self, obj):
        if obj.price is not None:
            price = float(obj.price)
            return format_html(
                '<strong style="color:#db2777;">${}</strong>', format(price, ".2f")
            )
        return "-"
    price_display.short_description = 'Retail'


# ============================================
# ORDER ADMIN
# ============================================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'status_badge', 'payment_method_display', 'total_display', 'created_at']
    list_filter = ['status', 'payment_method', 'created_at']
    search_fields = ['user__username', 'full_name', 'transaction_id', 'email']
    inlines = [OrderItemInline]
    list_per_page = 20
    readonly_fields = ['transaction_id', 'created_at', 'updated_at']

    def status_badge(self, obj):
        styles = {
            'pending': ('#b45309', '#fffbeb'),
            'paid': ('#15803d', '#f0fdf4'),
            'shipped': ('#1d4ed8', '#eff6ff'),
            'delivered': ('#15803d', '#f0fdf4'),
            'cancelled': ('#be123c', '#fff1f2'),
        }
        color, bg = styles.get(obj.status, ('#374151', '#f9fafb'))
        return format_html(
            '<span style="background:{}; color:{}; padding:4px 12px; border-radius:12px; '
            'font-size:10px; font-weight:800; text-transform:uppercase; letter-spacing:0.02em;">'
            '{}</span>',
            bg, color, obj.get_status_display(),
        )
    status_badge.short_description = 'Order Status'

    def payment_method_display(self, obj):
        return obj.get_payment_method_display()
    payment_method_display.short_description = 'Payment'

    def total_display(self, obj):
        if obj.total_price is not None:
            total = float(obj.total_price)
            return format_html(
                '<strong style="color:#111827;">${}</strong>', format(total, ".2f")
            )
        return "-"
    total_display.short_description = 'Revenue'



# ============================================
# REVIEW ADMIN
# ============================================

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating_stars', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['product__name', 'user__username', 'comment']

    def rating_stars(self, obj):
        if obj.rating is not None:
            stars = '⭐' * obj.rating
            return format_html('<span style="color:#fbbf24;">{}</span>', stars)
        return "-"
    rating_stars.short_description = 'Rating'


# ============================================
# WISH-LIST ADMIN
# ============================================

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'product_count']
    search_fields = ['user__username']

    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Items Saved'


# ============================================
# CART ADMIN
# ============================================

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'item_count', 'total_display', 'created_at']
    search_fields = ['user__username', 'user__email']
    inlines = [CartItemInline]

    def item_count(self, obj):
        return obj.items.count()
    item_count.short_description = 'Items'

    def total_display(self, obj):
        total = float(obj.total_price())
        return format_html(
            '<strong style="color:#db2777;">${}</strong>', format(total, ".2f")
        )
    total_display.short_description = 'Cart Total'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart', 'product', 'quantity', 'subtotal_display']
    list_filter = ['product__category']
    search_fields = ['cart__user__username', 'product__name']

    def subtotal_display(self, obj):
        if obj.product:
            total = float(obj.subtotal())
            return format_html(
                '<strong style="color: #db2777;">${}</strong>', format(total, ".2f")
            )
        return "-"
    subtotal_display.short_description = 'Subtotal'


# Register others (Wishlist and Review already registered via decorators)
# Cart and CartItem are now registered above via decorators.
