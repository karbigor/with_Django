from .views import shop_index, shop_products, shop_clients, shop_orders, add_product, add_order

from django.urls import path

app_name = 'shopapp2'

urlpatterns = [
    path('', shop_index, name='index'),
    path('products/', shop_products, name='products'),
    path('clients/', shop_clients, name='clients'),
    path('orders/', shop_orders, name='orders'),
    path('add_product/', add_product, name='add_product'),
    path('add_order/', add_order, name='add_order'),

]
