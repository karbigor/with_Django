from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

from .models import Product, Order
from django.contrib.auth.models import User, Group
from django.shortcuts import render, reverse, redirect
from django.http import HttpRequest, HttpResponseRedirect
from django.urls import get_resolver, reverse_lazy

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

class ProductsListView(ListView):
    template_name = 'shopapp2/shop-products.html'
    context_object_name = 'products'
    queryset = Product.objects.filter(archived=False)

class ProductDetailView(DetailView):
    template_name = 'shopapp2/product_detail.html'
    model = Product
    context_object_name = 'product'

class ProductUpdateView(UpdateView):
    template_name = 'shopapp2/update_product.html'
    model = Product
    fields = '__all__'
    context_object_name = 'product'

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

class ProductAdd(CreateView):
    template_name = 'shopapp2/add_product.html'
    model = Product
    fields = '__all__'
    success_url = reverse_lazy("shopapp2:products_list")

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
    context = {'clients': User.objects.all()}
    return render(request, 'shopapp2/shop-clients.html', context=context)


class OrderAdd(CreateView):
    template_name = 'shopapp2/add_order.html'
    model = Order
    fields = '__all__'
    success_url = reverse_lazy("shopapp2:orders")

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