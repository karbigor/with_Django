from django.db import models
from django.contrib.auth.models import User, Group
from django.db.models import PROTECT
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _, ngettext_lazy


class Product(models.Model):
    class Meta:
        verbose_name = _('Product')
        verbose_name_plural = _('Products')

    name = models.CharField(null=False, max_length=100, blank=False)
    description = models.TextField()
    price = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    discount = models.PositiveSmallIntegerField()
    created = models.DateTimeField(auto_now_add=True)
    archived = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def get_absolute_url(self):
        return reverse_lazy(f'shopapp2:product_detail', kwargs = {'pk': self.pk})

    @property
    def pure_price(self):
        if not self.price:
            self.price = 0
        if not self.discount:
            self.discount = 0
        return int(self.price) - int(self.discount)

    def __str__(self):
        return f'{self.name!r} - {self.price}'

class Order(models.Model):
    class Meta:
        verbose_name = _('Order')
        verbose_name_plural = _('Orders')

    address = models.CharField(null=False, max_length=300, blank=True)
    description = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    done = models.BooleanField(default=False)
    client = models.ForeignKey(User, on_delete=models.CASCADE)
    products = models.ManyToManyField(Product, related_name='orders')


    def __str__(self):
        return f'{self.pk!r} - {self.client}'