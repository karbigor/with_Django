from tempfile import template

from django.contrib.auth.views import LoginView

from .views import (index_view, MyLogout, set_cookie_view, get_cookie_view, RegisterView,
                    set_session_view, get_session_view, clear_cookie_and_session, AboutMeView, AboutView)
from django.urls import path

app_name = 'myauth'
urlpatterns = [
    path('', index_view, name='index'),
    path('register', RegisterView.as_view(), name='register'),
    path('about-me/', AboutMeView.as_view(), name='about-me'),
    path('about/<int:user_id>', AboutView.as_view(), name='about'),
    path('login/',
         LoginView.as_view(template_name='myauth/login.html', redirect_authenticated_user = True),
         name='login'),
    path('logout/', MyLogout.as_view(), name='logout'),
    path('cookie/set/', set_cookie_view, name='cookie-set'),
    path('cookie/get/', get_cookie_view, name='cookie-get'),
    path('session/set/', set_session_view, name='session-set'),
    path('session/get/', get_session_view, name='session-get'),
    path('clear/', clear_cookie_and_session, name='clear'),
]
