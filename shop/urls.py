from django.urls import path
from . import views

app_name='shop'
urlpatterns = [
    path('', views.home, name='home'),
    path('category/<slug:slug>/', views.category_view, name='category'),
    path('product/<int:pk>/', views.product_view, name='product'),
    path('cart/add/<int:pk>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('search_suggest/', views.search_suggest, name='search_suggest'),
    path('search/', views.search, name='search'),
    path('accounts/login/', views.user_login, name='login'),
    path('accounts/logout/', views.user_logout, name='logout'),
    path('cart/remove/<int:pk>/', views.remove_from_cart, name='remove_from_cart'),
    path('accounts/register/', views.register, name='register'),
    path('products/', views.all_products, name='all_products'),
    
    path("cart/update/<int:pk>/<str:action>/", views.update_cart_qty, name="update_cart_qty"),
    path("cart/", views.cart_view, name="cart"),
    # path("cart/update/<int:pk>/<str:action>/", views.update_cart_qty, name="update_cart_qty"),
    path("cart/remove/<int:pk>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.checkout, name="checkout"),
    path("order-confirm/<int:order_id>/", views.order_confirm, name="order_confirm"),
    
    path("checkout/", views.checkout, name="checkout"),
    path("invoice/<int:invoice_id>/", views.invoice_detail, name="invoice_detail"),
    path("invoice/<int:invoice_id>/download/", views.invoice_download, name="invoice_download"),
    path("invoice/<int:invoice_id>/skip/", views.invoice_skip, name="invoice_skip"),

    path("order-success/<int:order_id>/", views.order_success, name="order_success"),
    path("api/order-status/<int:order_id>/", views.order_status_api, name="order_status_api"),
    path("track-order/<int:order_id>/", views.track_order, name="track_order"),
    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
    
    
    ]
