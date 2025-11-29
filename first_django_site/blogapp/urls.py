from .views import blog_index, ArticlesViewSet, ArticleAdd, CategoryAdd, TagAdd
from django.urls import path, include

app_name = 'blogapp'


urlpatterns = [
    path('', blog_index, name='index'),
    path('articles-list', ArticlesViewSet.as_view(), name='articles-list'),
    path('article-add', ArticleAdd.as_view(), name='article-add'),
    path('category-add', CategoryAdd.as_view(), name='category-add'),
    path('tag-add', TagAdd.as_view(), name='tag-add'),
]
