import sys
from django.test import TestCase
from django.contrib.auth.models import Permission
from django.contrib.auth.models import User
from django.shortcuts import reverse
from .models import Order, Product

PASSWORD = 'qwertyasdf'

class OrderDetailViewTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        # На всякий случай, вдруг там что-то есть
        super().setUpClass()
        # Создаём пользователя
        cls.user = User.objects.create_user(username='Voffka', email='morkoffka@yandex.ru', password=PASSWORD)
        # Получаем разрешение
        permission = Permission.objects.get(codename='view_order', content_type__app_label='shopapp2')
        # Добавляем разрешение пользователю
        cls.user.user_permissions.add(permission)

    @classmethod
    def tearDownClass(cls):
        # Удаляем пользователя
        cls.user.delete()
        # На всякий случай, вдруг там что-то есть
        super().tearDownClass()

    def setUp(self):
        # Здесь логинимся и проверяем работу myauth/login одновременно
        response = self.client.post(reverse('myauth:login'),{'username': self.user.username, 'password': PASSWORD})
        self.assertRedirects(response, '/accounts', fetch_redirect_response=False)
        # Создадим товары
        self.created_products = {}
        for product_number in range(10):
            self.created_products[product_number] = Product.objects.create(
            name=f'T{product_number}',
            description = f'№{product_number}',
            price = product_number*10,
            discount = product_number,
            )
        # Проверим работу shop2/products_list
        all_products = self.client.get(reverse('shopapp2:products_list')).context['products']
        self.assertEqual(len(all_products), 10)
        # выберем продукты с нечётными идентификаторами
        even_products_ids = [product.pk for product in all_products if product.pk % 2 == 0]
        self.assertEqual(len(even_products_ids), 5)
        # Создадим заказ
        self.created_order = Order.objects.create(
        address='Москва, Кремль, Никулину',
        description = 'Срочно!',
        client = self.user,
        )
        # Наполним заказ товарами с нечётными идентификаторами
        self.created_order.products.set(even_products_ids)
        # Проверим работу shop2/orders и shop2/order
        all_orders = self.client.get(reverse('shopapp2:orders')).context['orders']
        self.assertEqual(len(all_orders), 1)
        products_in_order = self.client.get(reverse('shopapp2:order_detail', kwargs={'pk': all_orders[0].pk})).context['order'].products.all()
        self.assertEqual(len(products_in_order), 5)

    def tearDown(self):
        #  Всех убью, один останусь!
        self.created_order.delete()
        for num, product in self.created_products.items():
            product.delete()

    def test_order_details(self):
        # Проверяем работу about-me
        response = self.client.get(reverse('myauth:about-me'))
        self.assertIn(self.user.username, response.text)
        # Проверяем работу order/<pk>
        response = self.client.get(reverse('shopapp2:order_detail', kwargs={'pk': self.created_order.pk}))
        self.assertIn(self.created_order.address, response.text)
        self.assertIn(self.created_order.description, response.text)
        self.assertIn(f'Заказ - {self.created_order.pk}', response.text)


class OrdersExportTestCase(TestCase):
    fixtures = {
        'users-fixtures.json',
        'products-fixtures.json',
        'orders-fixtures.json',
        'group-fixtures.json',
    }
    @classmethod
    def setUpClass(cls):
        # На всякий случай, вдруг там что-то есть
        super().setUpClass()
        # Создаём пользователя
        cls.user = User.objects.create_user(username='Alex', email='runo@yandex.ru', password=PASSWORD)
        # Добавляем разрешение пользователю
        cls.user.is_staff = True
        cls.user.save()

    @classmethod
    def tearDownClass(cls):
        # Всё - под управление Джанго ) то-есть можно вообще не писать этот метод )))
        super().tearDownClass()


    def setUp(self):
        # Здесь логинимся и проверяем работу myauth/login одновременно
        response = self.client.post(reverse('myauth:login'),{'username': self.user.username, 'password': PASSWORD})
        self.assertRedirects(response, '/accounts', fetch_redirect_response=False)

    def test_orders(self):
        response = self.client.get(reverse('shopapp2:orders'))
        response_ = Order.objects.all()
        for order in response_:
            self.assertIn(f'Заказ № {order.pk}</a>, клиент - {order.client}', response.text)

    def test_dump_orders(self):
        response = self.client.get(reverse('shopapp2:dump_orders'))
        self.assertEqual(response.status_code, 200)
        orders = Order.objects.order_by('pk').all()
        data = [
            {'pk': order.pk,
             'address': order.address,
             'client': str(order.client),
             'created': str(order.created),
             'description': order.description
             }
            for order in orders
        ]
        self.assertEqual(response.json()['orders'], data)
