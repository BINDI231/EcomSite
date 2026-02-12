from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, PromoCode, Order, OrderItem
from .utils import fetch_best_google_image


# ================== CATEGORY ADMIN ==================
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)


# ================== PROMO CODE ADMIN ==================
@admin.register(PromoCode)
class PromoAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percent', 'active', 'start_date', 'end_date')
    list_filter = ('active',)
    search_fields = ('code',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'promo_display', 'created_at')
    list_filter = ('category',)
    search_fields = ('name',)

    readonly_fields = ('image_preview',)
    fields = [
        'name',
        'category',
        'price',
        'description',
        'image',      
        'image_url',
        'promocode',
        'image_preview',
    ]

    def save_model(self, request, obj, form, change):
        # If updating old product and image exists → DO NOT overwrite
        if change:
            old = Product.objects.filter(pk=obj.pk).first()
            if old and old.image:
                super().save_model(request, obj, form, change)
                return

        # Auto fetch if no image exists
        if not obj.image:
            public_id, secure_url, google_url = fetch_best_google_image(obj.name)

            if public_id:
                obj.image = public_id         # CloudinaryField expects public_id
                obj.image_url = secure_url    # store cloudinary URL in image_url

        super().save_model(request, obj, form, change)

    def image_preview(self, obj):
        if obj.image:
            try:
                return format_html(
                    '<img src="{}" style="max-height:150px;border-radius:6px;" />',
                    obj.image.url
                )
            except:
                return "(Preview unavailable)"
        return "(No image)"

    image_preview.short_description = "Image Preview"


    # Promo display
    def promo_display(self, obj):
        return obj.promo_badge() or "-"
    promo_display.short_description = "Offer"


# ================== ORDER + ORDER ITEMS ADMIN ==================
from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem


# ================= ORDER ITEM INLINE =================
class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price")


# ================= ORDER ADMIN =================
@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    # -------- Custom Columns --------
    def order_id(self, obj):
        return f"Order #{obj.id}"
    order_id.short_description = "Order ID"
    order_id.admin_order_field = "id"

    def payment_badge(self, obj):
        if obj.paid:
            return format_html(
                '<span style="background:#22c55e;color:white;'
                'padding:4px 12px;border-radius:14px;font-weight:bold;">PAID</span>'
            )
        return format_html(
            '<span style="background:#f59e0b;color:white;'
            'padding:4px 12px;border-radius:14px;font-weight:bold;">COD</span>'
        )
    payment_badge.short_description = "Payment"

    def payment_method(self, obj):
        return "Card" if obj.paid else "Cash"
    payment_method.short_description = "Payment Method"

    # -------- Admin Table --------
    list_display = (
        "order_id",
        "name",
        "email",
        "payment_badge",
        "payment_method",
        "status",
        "paid",
        "created_at",
    )

    # 🔑 IMPORTANT: prevent clicking Order ID (fixes error)
    list_display_links = ("name",)

    list_filter = ("status", "paid", "created_at")
    search_fields = ("name", "email", "mobile")
    ordering = ("-id",)

    readonly_fields = (
        "created_at",
        "paid",
    )

    inlines = [OrderItemInline]

    # -------- Admin Form Layout --------
    fieldsets = (
        ("Customer Info", {
            "fields": ("user", "name", "email", "mobile", "country_code")
        }),
        ("Address", {
            "fields": ("address_line2", "city", "state", "postal_code", "country")
        }),
        ("Order Status", {
            "fields": ("status", "paid")
        }),
        ("Delivery Info", {
            "fields": ("delivery_agent", "delivery_phone", "estimated_delivery")
        }),
        ("Timestamps", {
            "fields": ("created_at",)
        }),
    )
