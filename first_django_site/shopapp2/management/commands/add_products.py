from django.core.management import BaseCommand
from shopapp2.models import Product

class Command(BaseCommand):
    def handle(self, *args, **options):
        products=[{'name': 'TipTop', 'price': 100, 'discount': 5}, {'name': 'LiapShliop', 'price': 300, 'discount': 3}, {'name': 'OpKhlop', 'price': 200, 'discount': 9}]
        for one_product in products:
            product, created = Product.objects.get_or_create(name=one_product['name'], price=one_product['price'], discount=one_product['discount'])
            self.stdout.write(f'Создан товар {product.name}')
        self.stdout.write(self.style.SUCCESS('Процесс созидания окончен!'))