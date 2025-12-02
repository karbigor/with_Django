from django.shortcuts import render, redirect
from django.http import HttpRequest, HttpResponseRedirect
from django.urls import get_resolver
import sys

from django.views.generic import ListView, CreateView
from django.urls import reverse_lazy

from blogapp.models import Article, Category, Tag


def blog_index(request: HttpRequest):

    def get_full_urls():
        domain = 'http://127.0.0.1:8000/'
        urls = []

        def extract_paths(patterns, prefix=''):
            for pattern in patterns:
                sys.stderr.write(str(pattern.pattern) + "\n")
                if hasattr(pattern, 'url_patterns'):
                    extract_paths(pattern.url_patterns, prefix + str(pattern.pattern))
                else:
                    path = (prefix + str(pattern.pattern)).lstrip('/')
                    urls.append(f"{domain}{path}")

        extract_paths(get_resolver().url_patterns)
        return urls

    full_urls = get_full_urls()

    context = {"urls": full_urls}
    return render(request, 'blogapp/blog-index.html', context=context)

class ArticlesViewSet(ListView):
    template_name = 'blogapp/articles-list.html'
    context_object_name = 'articles'
    queryset = (Article.objects.select_related('author').select_related('category').prefetch_related('tags').defer('content'))

class ArticleAdd(CreateView):
    template_name = 'blogapp/article-add.html'
    model = Article
    fields = ['title', 'content', 'category', 'tags']
    success_url = reverse_lazy('blogapp:articles-list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        response = super().form_valid(form)
        return response



class CategoryAdd(CreateView):
    template_name = 'blogapp/category-add.html'
    model = Category
    fields = '__all__'
    success_url = reverse_lazy('blogapp:article-add')

class TagAdd(CreateView):
    template_name = 'blogapp/category-add.html'
    model = Tag
    fields = '__all__'
    success_url = reverse_lazy('blogapp:article-add')
