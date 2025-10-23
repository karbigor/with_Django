
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

def shop_index(request: HttpRequest):
    context = {"products": ['погода лётная - 15 минут, https://the_weather_is_flying.yes',
                            'удача в делах  - 3 штуки, https://good_luck_in_business.yes',
                            'депрессия всем врагам - 1 день, https://depression_to_all_enemies.yes']}
    return render(request, 'shopapp/shopindex.html', context=context)
