from django.db import models
from django.contrib.auth.models import User, Group
from django.db.models import PROTECT


class Product(models.Model):
    name = models.CharField(null=False, max_length=100, blank=False)
    description = models.TextField()
    price = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    discount = models.PositiveSmallIntegerField()
    created = models.DateTimeField(auto_now_add=True)
    archived = models.BooleanField(default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    @property
    def pure_price(self):
        return self.price - self.discount

    def __str__(self):
        return f'{self.name!r} - {self.price}'

class Order(models.Model):
    address = models.CharField(null=False, max_length=300, blank=True)
    description = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
    done = models.BooleanField(default=False)
    client = models.ForeignKey(User, on_delete=models.CASCADE)
    products = models.ManyToManyField(Product, related_name='orders')


    def __str__(self):
        return f'{self.pk!r} - {self.client}'