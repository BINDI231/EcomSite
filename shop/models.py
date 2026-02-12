from django.db import models
from cloudinary.models import CloudinaryField
from django.utils.text import slugify
from django.utils import timezone
from django.conf import settings
import cloudinary.uploader

User = settings.AUTH_USER_MODEL


# ========================= CATEGORY =========================
class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ========================= PROMO CODE =========================
class PromoCode(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percent = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)

    def is_valid_now(self):
        now = timezone.now()
        if not self.active:
            return False
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True

    def __str__(self):
        return f"{self.code} ({self.discount_percent}% OFF)"


# ========================= PRODUCT =========================
class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.SET_NULL, null=True)
    name = models.CharField(max_length=240)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = CloudinaryField('image', blank=True, null=True)
    image_url = models.URLField(blank=True, null=True)

    promocode = models.ForeignKey(PromoCode, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.image and self.image_url:
            try:
                upload = cloudinary.uploader.upload(
                    self.image_url,
                    folder=f"products/{self.name}"
                )
                self.image = upload["public_id"]
                self.image_url = upload["secure_url"]
            except Exception as e:
                print("Cloudinary Upload Error:", e)
        super().save(*args, **kwargs)

    def promo_price(self):
        if self.promocode and self.promocode.is_valid_now():
            discount = (self.price * self.promocode.discount_percent) / 100
            return self.price - discount
        return self.price

    def promo_badge(self):
        if self.promocode and self.promocode.is_valid_now():
            return f"{self.promocode.discount_percent}% OFF"
        return ""

    def __str__(self):
        return self.name


import uuid
from django.db import models
from django.contrib.auth.models import User


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    # =====================
    # Customer Details
    # =====================
    name = models.CharField(max_length=200, null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    mobile = models.CharField(max_length=20, null=True, blank=True)
    country_code = models.CharField(max_length=10, default="+91", null=True, blank=True)

    # =====================
    # Address
    # =====================
    address_line2 = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    # =====================
    # Payment
    # =====================
    paid = models.BooleanField(default=False)  # False = COD, True = PAID

    # =====================
    # Order Tracking Status
    # =====================
    STATUS_CHOICES = [
        ("placed", "Order Placed"),
        ("packed", "Packed"),
        ("shipped", "Shipped"),
        ("out_for_delivery", "Out for Delivery"),
        ("delivered", "Delivered"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="placed")

    # =====================
    # Delivery Partner Info
    # =====================
    delivery_agent = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        default="Delivery Partner Assigned"
    )
    delivery_phone = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        default="N/A"
    )

    # =====================
    # Delivery Time
    # =====================
    estimated_delivery = models.DateTimeField(null=True, blank=True)

    # =====================
    # Timestamps
    # =====================
    created_at = models.DateTimeField(auto_now_add=True)

    public_order_id = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        blank=True
    )

    def __str__(self):
        return f"Order #{self.pk} - {self.name}"

    def total_amount(self):
        return sum(item.subtotal() for item in self.items.all())

    # ======================================================
    # ✅ FINAL BUSINESS LOGIC (THIS IS THE KEY)
    # ======================================================
    def save(self, *args, **kwargs):

        # Generate public order ID only once
        if not self.public_order_id:
            self.public_order_id = "ORD-" + uuid.uuid4().hex[:8].upper()

        # ✅ ONLY convert COD → PAID when order is delivered
        # Card orders are already paid=True, so untouched
        if self.status == "delivered" and self.paid is False:
            self.paid = True

        super().save(*args, **kwargs)

# ========================= ORDER ITEM =========================
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def subtotal(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.product.name if self.product else 'Product'} x {self.quantity}"
    
    
from django.db import models
from django.contrib.auth.models import User
from decimal import Decimal


class Invoice(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    invoice_number = models.CharField(max_length=20, unique=True)
    date = models.DateTimeField(auto_now_add=True)

    customer_name = models.CharField(max_length=200)
    customer_email = models.EmailField()
    customer_address = models.TextField()

    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    gst_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    order = models.ForeignKey(Order, on_delete=models.CASCADE,null=True,
        blank=True ) 

    def __str__(self):
        return self.invoice_number

class InvoiceItem(models.Model):
    invoice = models.ForeignKey(
        "Invoice",
        related_name="items",
        on_delete=models.CASCADE
    )

    product_name = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    # IMPORTANT: keep this field NULLABLE if it exists
    payment_method = models.CharField(
        max_length=20,
        null=True,
        blank=True
    )

    def subtotal(self):
        return self.price * self.quantity
