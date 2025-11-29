from django.db import models
from django.db.models import ForeignKey, ManyToManyField, TextField, DateTimeField, CharField
from django.contrib.auth.models import User

class Author(models.Model):
    name = CharField(max_length=100, db_index=True)
    bio = TextField()

class Category(models.Model):
    name = CharField(max_length=40, db_index=True)
    def __str__(self):
        return f'{self.name}'

class Tag(models.Model):
    name = CharField(max_length=20)
    def __str__(self):
        return f'{self.name}'

class Article(models.Model):
    title = CharField(max_length = 200, db_index=True)
    content = TextField()
    pub_date = DateTimeField(auto_now_add=True, db_index=True)
    author = ForeignKey(User, on_delete=models.CASCADE)
    category = ForeignKey(Category, on_delete=models.CASCADE)
    tags = ManyToManyField(Tag, related_name='articles')