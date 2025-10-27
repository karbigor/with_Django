from .models import Product, Order
from django.contrib.auth.models import User, Group
from django.shortcuts import render, reverse, redirect
from django.http import HttpRequest, HttpResponse
from django.urls import get_resolver

from shopapp2.forms import ProductForm, OrderForm

def shop_index(request: HttpRequest):

    def get_full_urls():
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
        return urls

    full_urls = get_full_urls()

    context = {"urls": full_urls}
    return render(request, 'shopapp2/shop-index.html', context=context)

def shop_products(request: HttpRequest):
    context = {'products': Product.objects.all()}
    return render(request, 'shopapp2/shop-products.html', context=context)

def add_product(request: HttpRequest):
    if request.POST:
        form = ProductForm(request.POST)
        if form.is_valid():
            Product.objects.create(**form.cleaned_data)
            url = reverse('shopapp2:products')
            return redirect(url)
    else:
        form = ProductForm()
    context = {'form': form}
    return render(request, 'shopapp2/add.html', context=context)

def shop_clients(request: HttpRequest):
    context = {'clients': User.objects.all()}
    return render(request, 'shopapp2/shop-clients.html', context=context)

def shop_orders(request: HttpRequest):
    context = {'orders': Order.objects.prefetch_related('products').all()}
    return render(request, 'shopapp2/shop-orders.html', context=context)

def add_order(request: HttpRequest):
    if request.POST:
        form = OrderForm(request.POST)
        if form.is_valid():
            form.save()
            url = reverse('shopapp2:orders')
            return redirect(url)
    else:
        form = OrderForm()
    context = {'form': form}
    return render(request, 'shopapp2/add.html', context=context)