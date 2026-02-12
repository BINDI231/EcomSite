from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Product, Order, OrderItem, PromoCode
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .forms import OrderForm
from .models import Order, OrderItem, Product
from decimal import Decimal
from shop.models import Order
from datetime import timedelta
from xhtml2pdf import pisa
from django.template.loader import get_template
from django.http import HttpResponse
import uuid
from .models import Invoice, InvoiceItem, Product
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Sum
from django.utils import timezone
from datetime import timedelta

from django.contrib.auth.models import User
from .models import Order, Product, Invoice



# ---------- HOME ----------
def home(request):
    from collections import OrderedDict

    categories = Category.objects.all()
    products_by_category = OrderedDict()

    for cat in categories:
        prods = Product.objects.filter(category=cat).order_by('-created_at')[:4]
        if prods:
            products_by_category[cat] = prods

    return render(request, "shop/home.html", {
        "products_by_category": products_by_category,
        "cart_count": len(request.session.get("cart", {})),
        "categories": categories,
    })


# ---------- CATEGORY ----------
# def category_view(request, slug):
#     cat = get_object_or_404(Category, slug=slug)
#     products = cat.products.all()
#     return render(request, 'shop/category.html', {'category': cat, 'products': products})
from django.shortcuts import render, get_object_or_404
from .models import Category, Product

def category_view(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category)

    return render(request, "shop/category.html", {
        "category": category,
        "products": products,
    })


# ---------- PRODUCT ----------
def product_view(request, pk):
    p = get_object_or_404(Product, pk=pk)
    return render(request, 'shop/product.html', {'p': p})


# ---------- ADD TO CART ----------
def add_to_cart(request, pk):
    cart = request.session.get('cart', {})
    cart[str(pk)] = cart.get(str(pk), 0) + 1
    request.session['cart'] = cart
    # messages.success(request, 'Product added to cart')
    return redirect(request.META.get('HTTP_REFERER', '/'))


# ---------- CART VIEW (PROMOCODE FIX ADDED) ----------
def cart_view(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for pid, qty in cart.items():
        product = get_object_or_404(Product, pk=int(pid))

        price = product.price() if callable(product.price) else product.price
        promo_price = (
            product.promo_price() if callable(product.promo_price) else product.promo_price
        )

        subtotal = promo_price * qty
        saved = (price - promo_price) * qty

        items.append({
            "product": product,
            "quantity": qty,
            "subtotal": subtotal,
            "saved": saved
        })

        total += subtotal

    # ---------- SHOW AVAILABLE PROMO CODE ----------
    promo = PromoCode.objects.filter(
    active=True,
    start_date__lte=timezone.now(),
    end_date__gte=timezone.now()
).first()


    return render(request, 'shop/cart.html', {
        "items": items,
        "total": total,
        "promo": promo
    })


# ---------- UPDATE CART QUANTITY ----------
def update_cart_qty(request, pk, action):
    cart = request.session.get("cart", {})
    pk = str(pk)

    if pk in cart:
        if action == "plus":
            cart[pk] += 1
        elif action == "minus" and cart[pk] > 1:
            cart[pk] -= 1

    request.session["cart"] = cart
    return redirect("shop:cart")


# ---------- REMOVE FROM CART ----------
def remove_from_cart(request, pk):
    cart = request.session.get("cart", {})
    if str(pk) in cart:
        del cart[str(pk)]
    request.session["cart"] = cart
    # messages.success(request, "Item removed from cart")
    return redirect("shop:cart")

# ---------- SEARCH ----------
def search_suggest(request):
    q = request.GET.get('q', '')
    suggestions = []

    if q:
        prods = Product.objects.filter(name__icontains=q)[:8]
        suggestions = [p.name for p in prods]

    return JsonResponse({'suggestions': suggestions})


def search(request):
    q = request.GET.get('q', '')
    products = Product.objects.filter(Q(name__icontains=q) | Q(description__icontains=q))
    return render(request, 'shop/search.html', {'products': products, 'query': q})


# ---------- LOGIN ----------
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('shop:home')
        else:
            messages.error(request, 'Invalid credentials')
    return render(request, 'shop/login.html')


# ---------- LOGOUT ----------
def user_logout(request):
    logout(request)
    return redirect('shop:home')


# ---------- REGISTER ----------
def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        p1 = request.POST["password1"]
        p2 = request.POST["password2"]

        if p1 != p2:
            messages.error(request, "Passwords do not match")
            return redirect("shop:register")

        User.objects.create_user(username=username, email=email, password=p1)
        messages.success(request, "Account created successfully!")
        return redirect("shop:login")

    return render(request, "shop/register.html")


# ---------- ALL PRODUCTS (PAGINATION) ----------
def all_products(request):
    product_list = Product.objects.all().order_by('-created_at')

    paginator = Paginator(product_list, 8)
    page_number = request.GET.get("page")
    products = paginator.get_page(page_number)

    return render(request, "shop/all_products.html", {
        "products": products,
        "categories": Category.objects.all(),
        "cart_count": len(request.session.get("cart", {})),
    })

def get_cart_items(request):
    cart = request.session.get("cart", {})
    items = []
    total = 0

    for pid, qty in cart.items():
        try:
            product = Product.objects.get(id=pid)
        except Product.DoesNotExist:
            continue

        price = float(product.price)
        subtotal = price * qty

        items.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": qty,
            "price": price,
            "total": subtotal
        })

        total += subtotal

    return items, total

def clear_cart(request):
    request.session["cart"] = {}
    request.session.modified = True
    
    from django.shortcuts import get_object_or_404

@login_required
def order_confirm(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "shop/order_confirm.html", {"order": order})

def get_cart_items_from_request(request):
    cart = request.session.get("cart", {})
    items = []

    for pid, qty in cart.items():
        product = Product.objects.get(id=int(pid))
        promo_price = float(product.promo_price())

        items.append({
            "product_id": product.id,
            "product_name": product.name,
            "quantity": qty,
            "price": promo_price,
            "total": promo_price * qty
        })

    return items
@login_required
def order_confirm(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, "shop/order_confirm.html", {"order": order})

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
import uuid

from .models import Product, Order, OrderItem, Invoice, InvoiceItem


# =========================
# PAYMENT TIMEOUT CHECK
# =========================
def is_payment_expired(request):
    start_time = request.session.get("payment_start_time")

    if not start_time:
        return True

    start_time = timezone.datetime.fromisoformat(start_time)
    start_time = start_time.replace(tzinfo=timezone.get_current_timezone())

    return timezone.now() > start_time + timedelta(minutes=3)


# =========================
# CHECKOUT VIEW
# =========================
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from decimal import Decimal
import uuid

from .models import Product, Order, OrderItem, Invoice, InvoiceItem


@login_required(login_url="shop:login")
def checkout(request):

    # ===============================
    # GET CART
    # ===============================
    cart = request.session.get("cart", {})

    if not cart:
        messages.error(request, "Your cart is empty!")
        return redirect("shop:cart")

    # ===============================
    # PAYMENT DATA FROM FORM
    # ===============================
    payment_method = request.POST.get("payment_method", "cash")
    card_paid = request.POST.get("card_paid") == "1"

    # ===============================
    # CALCULATE TOTAL
    # ===============================
    subtotal = Decimal("0.00")
    items = []

    for product_id, qty in cart.items():
        product = get_object_or_404(Product, id=product_id)

        # promo price if available
        price = (
            product.promo_price()
            if product.promocode and product.promocode.is_valid_now()
            else product.price
        )

        line_total = price * qty
        subtotal += line_total

        items.append({
            "product": product,
            "quantity": qty,
            "price": price
        })

    gst_rate = Decimal("0.18")
    gst = (subtotal * gst_rate).quantize(Decimal("0.01"))
    total = subtotal + gst

    # ===============================
    # ✅ CREATE ORDER FIRST (IMPORTANT)
    # ===============================
    order = Order.objects.create(
        user=request.user,
        name=request.user.username,
        email=request.user.email,
        paid=False,            # default unpaid
        status="placed"
    )

    # ===============================
    # CREATE ORDER ITEMS
    # ===============================
    for item in items:
        OrderItem.objects.create(
            order=order,
            product=item["product"],
            quantity=item["quantity"],
            price=item["price"]
        )

    # ===============================
    # PAYMENT LOGIC
    # ===============================
    if payment_method == "card" and card_paid:
        order.paid = True
        order.save()
        messages.success(request, "Card payment successful!")
    else:
        order.paid = False   # Cash on Delivery
        order.save()

    # ===============================
    # CREATE INVOICE
    # ===============================
    invoice = Invoice.objects.create(
        user=request.user,
        invoice_number="INV-" + str(uuid.uuid4())[:8],
        customer_name=request.user.username,
        customer_email=request.user.email,
        customer_address="N/A",
        subtotal=subtotal,
        gst_amount=gst,
        total_amount=total
    )

    # ===============================
    # CREATE INVOICE ITEMS
    # ===============================
   
    for item in items:
        payment_method = "card" if order.paid else "cash"

        InvoiceItem.objects.create(
            invoice=invoice,        
            product_name=item["product"].name,
            quantity=item["quantity"],
            price=item["price"],
            payment_method=payment_method
        )


    # ===============================
    # CLEAR CART
    # ===============================
    request.session["cart"] = {}

    # ===============================
    # REDIRECT TO INVOICE PAGE
    # ===============================
    return redirect("shop:invoice_detail", invoice.id)


def invoice_download(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)

    template = get_template("shop/invoice_pdf.html")
    html = template.render({"invoice": invoice})

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f"attachment; filename={invoice.invoice_number}.pdf"

    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse("Error generating PDF")

    return response

    i
def invoice_detail(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)
    return render(request, "shop/invoice_detail.html", {"invoice": invoice})


def invoice_download(request, invoice_id):
    invoice = get_object_or_404(Invoice, id=invoice_id)

    # Load invoice PDF template
    template = get_template("shop/invoice_pdf.html")
    html = template.render({"invoice": invoice})

    # PDF response
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f"attachment; filename={invoice.invoice_number}.pdf"

    # Create PDF
    pisa_status = pisa.CreatePDF(html, dest=response)

    if pisa_status.err:
        return HttpResponse("Error generating PDF")

    # IMPORTANT: return PDF, DO NOT REDIRECT
    return response

def invoice_skip(request, invoice_id):
    messages.success(request, "Order Confirmed Successfully!")
    return redirect("shop:order_success", invoice_id)


def order_success(request, order_id):
    # Example delivery date = next day
    delivery_date = timezone.now() + timedelta(hours=1)

    return render(request, "shop/order_success.html", {
        "order_id": order_id,
        "delivery_date": delivery_date.date()
    })

def auto_update_order_status(order):
    now = timezone.now()
    diff = (now - order.created_at).total_seconds()

    if diff > 12*60:
        order.status = "delivered"
    elif diff > 6*60:
        order.status = "out_for_delivery"
    elif diff > 4*60:
        order.status = "shipped"
    elif diff > 2*60:
        order.status = "packed"
    else:
        order.status = "placed"
    order.save()

@login_required
def track_order(request, order_id):

    if request.user.is_staff or request.user.is_superuser:
        # ADMIN: can track any order
        order = Order.objects.filter(id=order_id).first()
    else:
        # CUSTOMER: only their own order
        order = Order.objects.filter(
            id=order_id,
            user=request.user
        ).first()

    if not order:
        return render(request, "shop/track_order.html", {
            "error": "Order not found"
        })

    # ============================
    # ✅ ADD 1: AUTO UPDATE STATUS
    # ============================
    auto_update_order_status(order)

    # ============================
    # ✅ ADD 2: ESTIMATED DELIVERY
    # ============================
    if not order.estimated_delivery:
        order.estimated_delivery = order.created_at + timedelta(days=1)
        order.save(update_fields=["estimated_delivery"])

    # ============================
    # ✅ ADD 3: STATUS FLOW (UI)
    # ============================
    status_flow = [
        "placed",
        "packed",
        "shipped",
        "out_for_delivery",
        "delivered",
    ]

    current_index = status_flow.index(order.status)

    status_progress = {
        status: i <= current_index
        for i, status in enumerate(status_flow)
    }

    # ============================
    # ✅ ADD 4: STATUS LIST (FOR YOUR HTML)
    # ============================
    status_list = {
        "placed": ["placed", "packed", "shipped", "out_for_delivery", "delivered"],
        "packed": ["packed", "shipped", "out_for_delivery", "delivered"],
        "shipped": ["shipped", "out_for_delivery", "delivered"],
        "out_for_delivery": ["out_for_delivery", "delivered"],
    }

    # ============================
    # ✅ RETURN CONTEXT (ALL TOGETHER)
    # ============================
    return render(request, "shop/track_order.html", {
        "order": order,
        "status_flow": status_flow,
        "status_progress": status_progress,
        "status_list": status_list,          # ✅ ADDED (REQUIRED)
        "estimated_delivery": order.estimated_delivery,
    })


def order_status_api(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    auto_update_order_status(order)

    return JsonResponse({
        "status": order.status
    })


def admin_login(request):
    if request.user.is_authenticated and request.user.is_staff:
        return redirect('shop:admin_dashboard')

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('shop:admin_dashboard')
        else:
            messages.error(request, "Invalid admin credentials")

    return render(request, "shop/admin_login.html")
from django.contrib.auth.decorators import user_passes_test

def is_admin(user):
    return user.is_authenticated and user.is_staff

@user_passes_test(is_admin, login_url='shop:admin_login')
def admin_dashboard(request):
    return render(request, "shop/admin_dashboard.html")  

def is_payment_expired(request):
    start_time = request.session.get("payment_start_time")

    if not start_time:
        return True

    start_time = timezone.datetime.fromisoformat(start_time)
    start_time = start_time.replace(tzinfo=timezone.get_current_timezone())

    return timezone.now() > start_time + timedelta(minutes=3)


@user_passes_test(is_admin, login_url='shop:admin_login')
def admin_dashboard(request):
    # =========================
    # BASIC COUNTS
    # =========================
    total_orders = Order.objects.count()
    total_products = Product.objects.count()
    total_users = User.objects.count()

    # =========================
    # REVENUE CALCULATION
    # =========================
    total_revenue = Invoice.objects.aggregate(
        total=Sum("total_amount")
    )["total"] or 0

    # =========================
    # ORDER STATUS COUNTS
    # =========================
    pending_orders = Order.objects.exclude(status="delivered").count()
    delivered_orders = Order.objects.filter(status="delivered").count()

    # =========================
    # TODAY'S STATS
    # =========================
    today = timezone.now().date()

    today_orders = Order.objects.filter(created_at__date=today).count()
    today_revenue = Invoice.objects.filter(
        date__date=today
    ).aggregate(total=Sum("total_amount"))["total"] or 0

    # =========================
    # RECENT ORDERS (TABLE)
    # =========================
    recent_orders = Order.objects.select_related("user").order_by("-created_at")[:8]

    # =========================
    # CONTEXT DATA
    # =========================
    context = {
        "total_orders": total_orders,
        "total_products": total_products,
        "total_users": total_users,
        "total_revenue": total_revenue,

        "pending_orders": pending_orders,
        "delivered_orders": delivered_orders,

        "today_orders": today_orders,
        "today_revenue": today_revenue,

        "recent_orders": recent_orders,
    }

    return render(request, "shop/admin_dashboard.html", context)
