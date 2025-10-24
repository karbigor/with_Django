from .views import shop_index, shop_products, shop_clients, shop_orders

from django.urls import path

app_name = 'shopapp2'

urlpatterns = [
    path('', shop_index, name='index'),
    path('products/', shop_products, name='products'),
    path('clients/', shop_clients, name='clients'),
    path('orders/', shop_orders, name='orders'),
]
