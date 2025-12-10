from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from shopapp2.models import Product


class ShopSitemap(Sitemap):
    changefreq = 'weekly'
    priority = 0,5

    def items(self):
        return Product.objects.filter(archived=False).order_by('name')

