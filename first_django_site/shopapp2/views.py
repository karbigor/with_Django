from timeit import default_timer

from django.contrib.auth.mixins import PermissionRequiredMixin, UserPassesTestMixin, LoginRequiredMixin
from django.contrib.syndication.views import Feed
from django.core.cache import cache
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, View
from logging import getLogger

from .models import Product, Order
from django.contrib.auth.models import User, Group
from django.shortcuts import render, reverse, redirect, get_object_or_404
from django.http import HttpRequest, HttpResponseRedirect, JsonResponse
from django.urls import get_resolver, reverse_lazy
from django.utils.translation import gettext_lazy as _
import sys
from shopapp2.forms import ProductForm, OrderForm
from rest_framework.viewsets import ModelViewSet
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from .serializers import ProductSerializer, OrderSerializer

log = getLogger(__name__)

class ProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    filter_backends = [
        SearchFilter,
        OrderingFilter
    ]
    search_fields = [
        'name',
        'description',
    ]
    ordering_fields = [
        'name',
        'price',
        'discount',
    ]

class OrderViewSet(ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    filter_backends = [
        DjangoFilterBackend,
        OrderingFilter
    ]

    filterset_fields = [
        'address',
        'client',
        'done',
    ]
    ordering_fields = [
        'address',
        'client',
        'done',
    ]


def shop_index(request: HttpRequest):

    def get_full_urls():
        log.debug('Ищем все url-ы сайта.')
        domain = 'http://127.0.0.1:8000/'
        urls = []

        def extract_paths(patterns, prefix=''):
            for pattern in patterns:
                if hasattr(pattern, 'url_patterns'):
                    extract_paths(pattern.url_patterns, prefix + str(pattern.pattern))
                else:
                    path = (prefix + str(pattern.pattern)).lstrip('/')
                    urls.append(f"{domain}{path}")

        extract_paths(get_resolver().url_patterns)
        log.info("Нашли url-ы:")
        for url in urls:
            log.info('%s', url)
        return urls

    full_urls = get_full_urls()

    context = {"urls": full_urls}
    return render(request, 'shopapp2/shop-index.html', context=context)

class ProductsListView(ListView):
    template_name = 'shopapp2/shop-products.html'
    context_object_name = 'products'
    queryset = Product.objects.filter(archived=False)

class ProductDetailView(DetailView):
    template_name = 'shopapp2/product_detail.html'
    model = Product
    context_object_name = 'product'

class ProductUpdateView(PermissionRequiredMixin, UserPassesTestMixin, UpdateView):
    permission_required = 'shopapp2.change_product'
    template_name = 'shopapp2/update_product.html'
    model = Product
    fields = ['name', 'description', 'price', 'discount', 'archived', ]
    context_object_name = 'product'
    def test_func(self):
        user = self.request.user
        return user.is_superuser or self.get_object().created_by == user

    def get_success_url(self):
        return reverse_lazy("shopapp2:product_detail", kwargs={'pk': self.object.pk})

class ProductArchiveView(DeleteView):
    model = Product
    success_url = reverse_lazy("shopapp2:products_list")

    def form_valid(self, form):
        success_url = self.get_success_url()
        self.object.archived = True
        self.object.save()
        return HttpResponseRedirect(success_url)


class ProductAdd(PermissionRequiredMixin, CreateView):
    permission_required = 'shopapp2.add_product'
    template_name = 'shopapp2/add_product.html'
    model = Product
    fields = ['name', 'description', 'price', 'discount', 'archived',]
    success_url = reverse_lazy("shopapp2:products_list")
    def form_valid(self, form):
        namememe = _('qwerty asdf')
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        return response

class OrderList(ListView):
    template_name = 'shopapp2/shop-orders.html'
    context_object_name = 'orders'
    model = Order

class OrderDetailView(DetailView):
    template_name = 'shopapp2/order_detail.html'
    model = Order
    context_object_name = 'order'

class OrderUpdateView(UpdateView):
    template_name = 'shopapp2/update_order.html'
    model = Order
    fields = '__all__'
    context_object_name = 'order'

    def get_success_url(self):
        return reverse_lazy("shopapp2:order_detail", kwargs={'pk': self.object.pk})

class OrderDeleteView(DeleteView):
    model = Order
    success_url = reverse_lazy("shopapp2:orders")



def shop_clients(request: HttpRequest):
    context = {'clients': User.objects.all(), 'current_user': request.user.username,
               'current_user_permissions': request.user.get_all_permissions()}
    return render(request, 'shopapp2/shop-clients.html', context=context)


class OrderAdd(CreateView):
    template_name = 'shopapp2/add_order.html'
    model = Order
    fields = '__all__'
    success_url = reverse_lazy("shopapp2:orders")

class DumpOrders(UserPassesTestMixin, View):
    def test_func(self):
        user = self.request.user
        return user.is_staff or user.is_superuser

    def get(self, request):
        orders = Order.objects.order_by('pk').all()
        orders_json = [{
            'pk': order.pk,
            'address': order.address,
            'client': str(order.client),
            'created': str(order.created),
            'description': order.description
        }
        for order in orders
        ]
        return JsonResponse({'orders': orders_json})

class LatestProductsFeed(Feed):
    title = 'Rss-лента товаров shopapp2'
    description = 'Самые свежие поступления на нашам сайте'
    link = reverse_lazy('shopapp2:products_list')

    def items(self):
        return (Product.objects.filter(archived=False).order_by('-created')[:7])

    def item_title(self, item: Product):
        return item.name

    def item_description(self, item: Product):
        return item.description[:200]

    def item_link(self, item: Product):
        return reverse_lazy('shopapp2:product_detail', kwargs={'pk': item.pk})

class UserOrdersListView(LoginRequiredMixin, ListView):
    template_name = 'shopapp2/user-orders.html'
    context_object_name = 'orders'

    def get_queryset(self):
        self.owner = User.objects.filter(pk=self.kwargs['user_id']).first()
        queryset = Order.objects.filter(client=self.owner)
        return queryset

    def get_context_data(self, **kwargs):
        user_id = None
        if self.owner:
            user_id = self.owner.pk
        user = get_object_or_404(User, pk = user_id)
        context = super().get_context_data(**kwargs)
        context['owner'] = user
        context['time_running'] = default_timer()
        return context

class DumpUserOrders(LoginRequiredMixin, View):
    def test_func(self):
        user = self.request.user
        return user.is_staff or user.is_superuser

    def get(self, request, user_id):
        cache_key = f'{user_id} products data'
        orders_json = cache.get(cache_key)
        if not orders_json:
            owner = User.objects.filter(pk=user_id).first()
            if owner:
                user_id = owner.pk
            user = get_object_or_404(User, pk = user_id)
            orders = Order.objects.filter(client=user.pk).order_by('pk')

            orders_json = [{
                'pk': order.pk,
                'address': order.address,
                'client': str(order.client),
                'created': str(order.created),
                'description': order.description,
                'load_time': default_timer()
            }
            for order in orders
            ]
            cache.set(cache_key, orders_json, 180)
        return JsonResponse({'orders': orders_json})

#def add_order(request: HttpRequest):
#    if request.POST:
#        form = OrderForm(request.POST)
#        if form.is_valid():
#            form.save()
#            url = reverse('shopapp2:orders')
#            return redirect(url)
#    else:
#        form = OrderForm()
#    context = {'form': form}
#    return render(request, 'shopapp2/add_product.html', context=context)