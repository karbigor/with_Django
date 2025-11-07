from telnetlib import LOGOUT

from django.contrib.auth.views import LogoutView
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse_lazy


# Create your views here.

def index_view(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        context = {'user':  request.user.username}
    else:
        context = {'user': ''}
    return HttpResponse(render(request, 'myauth/index.html', context=context))

class MyLogout(LogoutView):
    next_page = reverse_lazy('myauth:index')

def set_cookie_view(request:HttpRequest) -> HttpResponse:
    response = HttpResponse('Кукиш установлен')
    response.set_cookie('Cookish', 'For you!', max_age=3600)
    return response

def get_cookie_view(request:HttpRequest) -> HttpResponse:
    value = request.COOKIES.get('Cookish', 'VigVam!')
    return HttpResponse(f'Кукиш-значение: {value!r}')

def set_session_view(request:HttpRequest) -> HttpResponse:
    request.session['SessionName'] = f"{request.user}'s session"
    return HttpResponse('Имя сессии установлено.')

def get_session_view(request:HttpRequest) -> HttpResponse:
    value = request.session.get('SessionName', 'Noname')
    return HttpResponse(f'Имя сессии: {value!r}')

def clear_cookie_and_session(request: HttpRequest) -> HttpResponse:
    response = HttpResponse('Кукиш уничтожен, сессия тоже.')
    response.set_cookie('Cookish', '', max_age=0)
    try:
        request.session.pop('SessionName')
    except:
        ... # На случай, если сессия не поименована...
    return response