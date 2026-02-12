def cart_count(request):
    cart = request.session.get('cart', {})
    count = sum(cart.values()) if cart else 0
    return {'cart_count': count}
from .models import Product

def all_products_slider(request):
    return {
        "all_products": Product.objects.all()[:50]   # limit to 50 images
    }
    
from .models import Category

def categories_processor(request):
    return {
        "categories": Category.objects.all()
    }
