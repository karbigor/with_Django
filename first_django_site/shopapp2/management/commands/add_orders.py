from django.core.management import BaseCommand
from shopapp2.models import Order, Product
from django.contrib.auth.models import User, Group

class Command(BaseCommand):
    def handle(self, *args, **options):
        clients = User.objects.all()
        products = Product.objects.all()
        orders = [{'client': clients[0], 'products': [products[0], products[1], products[2]]}, {'client': clients[1], 'products': [products[0], products[2]]},]
        for one_order in orders:
            order, created = Order.objects.get_or_create(client = one_order['client'])
            if created:
                self.stdout.write(f'Заказ {order} создан')
            else:
                self.stdout.write(f'Заказ {order} найден')
            for one_product in one_order['products']:
                order.products.add(one_product)
                self.stdout.write(f'Товар {one_product} добавлен в заказ {order}')
                order.save()
        self.stdout.write(self.style.SUCCESS('Созидание заказов успешно завершено!'))