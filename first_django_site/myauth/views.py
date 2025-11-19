import sys
from telnetlib import LOGOUT

from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.views import LogoutView
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView
from .models import Profile
from django.contrib.auth.models import User


class AboutMeView(TemplateView):
    template_name = 'myauth/about_me.html'
    def post(self, request, *args, **kwargs):
        user = self.request.user
        profile,  create = Profile.objects.get_or_create(user=user)
        profile.avatar = request.FILES['avatar']
        profile.save()
        sys.stderr.write(profile.avatar.url)
        return redirect('myauth:about-me')

class AboutView(TemplateView):
    template_name = 'myauth/about.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_id = self.kwargs['user_id']
        user = get_object_or_404(User, id=user_id)
        context['user'] = user
        context['profile'] = getattr(user, 'profile', None)
        context['own'] = False
        if self.request.user == user or self.request.user.is_staff:
            context['own'] = True
        return context

    def post(self, request, *args, **kwargs):
        user_id = self.kwargs['user_id']
        user = get_object_or_404(User, id=user_id)
        profile = getattr(user, 'profile', None)
        if self.request.user == user or self.request.user.is_staff:
            profile.avatar = request.FILES['avatar']
            profile.save()
        return redirect('myauth:about', user_id=user.pk)

class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'myauth/register.html'
    success_url = reverse_lazy('myauth:about-me')

    def form_valid(self, form):
        response = super().form_valid(form)
        Profile.objects.create(user=self.object)
        name = form.cleaned_data.get('username')
        password = form.cleaned_data.get('password1')
        user = authenticate(
            self.request,
            username = name,
            password = password
        )
        login(request=self.request, user=user)
        return response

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