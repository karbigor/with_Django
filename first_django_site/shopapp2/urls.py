from .views import (shop_index, ProductsListView, OrderUpdateView, OrderDeleteView, OrderDetailView,
                    ProductDetailView, ProductUpdateView, ProductArchiveView, shop_clients,
                    OrderList, ProductAdd, OrderAdd, DumpOrders, LatestProductsFeed, ProductViewSet,
                    OrderViewSet, UserOrdersListView, DumpUserOrders)

from django.urls import path, include
from rest_framework.routers import DefaultRouter

app_name = 'shopapp2'
routers = DefaultRouter()
routers.register("products", ProductViewSet)
routers.register("orders", OrderViewSet)

urlpatterns = [
    path('', shop_index, name='index'),
    path('products/', ProductsListView.as_view(), name='products_list'),
    path('product/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('products/latest/feed/', LatestProductsFeed(), name='products_feed'),
    path('api/', include(routers.urls)),
    path('order/<int:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('product_update/<int:pk>/', ProductUpdateView.as_view(), name='product_update'),
    path('product_archive/<int:pk>/', ProductArchiveView.as_view(), name='product_archive'),
    path('order_update/<int:pk>/', OrderUpdateView.as_view(), name='order_update'),
    path('order_delete/<int:pk>/', OrderDeleteView.as_view(), name='order_delete'),
    path('clients/', shop_clients, name='clients'),
    path('orders/', OrderList.as_view(), name='orders'),
    path('users/<int:user_id>/orders/', UserOrdersListView.as_view(), name='users_orders'),
    path('users/<int:user_id>/orders/export/', DumpUserOrders.as_view(), name='export_users_orders'),
    path('dump_orders/', DumpOrders.as_view(), name='dump_orders'),
    path('add_product/', ProductAdd.as_view(), name='add_product'),
    path('add_order/', OrderAdd.as_view(), name='add_order'),
]
