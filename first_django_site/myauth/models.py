from django.db import models
from django.contrib.auth.models import User
from django.db.models import CASCADE, ImageField

def avatar_path(instance: 'User', filename: str) -> str:
    return f'users/user {instance.pk}/avatar/{filename}'

# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    agreement_accepted = models.BooleanField(default=False)
    avatar = ImageField(null=True, blank=True, upload_to=avatar_path)
