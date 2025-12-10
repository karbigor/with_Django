from io import TextIOWrapper
from django.contrib import admin
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.urls import path
import json

from shopapp2.forms import JSONImportForm
from shopapp2.models import Product, Order
from shopapp2.admin_mixins import ExportAsCSVMixin


class ProductInLine(admin.StackedInline):
    model = Order.products.through

class OrderInLine(admin.StackedInline):
    model = Product.orders.through

@admin.action(description='Archive product')
def mark_archived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=True)

@admin.action(description='Unrchive product')
def mark_unarchived(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(archived=False)

@admin.action(description='Mark as done')
def mark_as_done(modeladmin: admin.ModelAdmin, request: HttpRequest, queryset: QuerySet):
    queryset.update(done=True)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):

    def percent_of_discount(self, obj: Product) -> str:
        if obj.price == 0:
            return '0%'
        return f'{round((obj.discount/obj.price)*100, 2)}%'

    list_display = 'pk', 'name', 'price', 'discount', 'description', "archived"
    # readonly_fields - иначе нельзя добавить в fieldsets
    readonly_fields = 'pure_price', 'percent_of_discount'
    list_display_links = ['name']
    search_fields = 'name', 'price', 'discount'
    ordering = ["-name"]
    inlines = [OrderInLine, ]
    actions = [mark_archived, mark_unarchived, 'export_csv']
    # разбиение на разные секции с разными свойствами
    fieldsets = [
        (None, {'fields': ('name', 'description')}),
        ("Price options", {'fields': ('price', 'discount', 'pure_price', 'percent_of_discount'), 'classes': ('wide',)}),
        ('Extra options', {'fields':('archived',), 'classes': ('collapse',)})
    ]

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    change_list_template = 'shopapp2/orders_changelist.html'

    list_display = 'pk', 'client_verbose', 'address', 'done'
    list_display_links = ['pk']
    search_fields = 'client', 'address'
    ordering = ["-address"]
    inlines = [ProductInLine, ]
    actions = [mark_as_done,]
    def get_queryset(self, request):
        return Order.objects.select_related('client').prefetch_related('products')

    def client_verbose(self, obj: Order):
        return obj.client.first_name or obj.client.username

    def import_json(self, request: HttpRequest) -> HttpResponse:
        if request.method == 'GET':
            form = JSONImportForm
            context = {
                'form': form,
            }
            return render(request, 'admin/json_form.html', context)
        else:
            form = JSONImportForm(request.POST, request.FILES)
            if not form.is_valid():
                context = {
                    'form': form,
                }
                return render(request, 'admin/json_form.html', context, status=400)
            json_file = TextIOWrapper(form.files["json_file"].file, encoding=request.encoding)
            reader = json.load(json_file)
            for row in reader:
                products_ids = row.pop('products_ids')
                created_order = Order.objects.create(**row)
                created_order.products.add(*products_ids)

            self.message_user(request, "Данные импортированы в json-файл")
            return redirect("..")

    def get_urls(self):
        urls = super().get_urls()
        new_urls = [
            path('import-orders-json/', self.import_json, name = 'import_orders_json', )
        ]
        return new_urls + urls
#admin.site.register(Product)
#admin.site.register(Order)
