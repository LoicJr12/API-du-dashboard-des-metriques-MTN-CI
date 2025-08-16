from django.contrib.auth.models import AbstractUser
from django.db import models

GROUPE_NAME_CHOICES = (
    ('user', 'user_group'),
    ('administrator', 'admin_group'),
)

TYPE_APP_CHOICES = (
    ('exe', 'executable'),
    ('web_app', 'web app'),
)

TYPE_METRICS_CHOICES = (
    ('application', 'application'),
    ('serveur', 'serveur'),
)


class UserGroup(models.Model):
    name = models.CharField(max_length=255, choices=GROUPE_NAME_CHOICES, default="user_group", unique=True)


class User(AbstractUser):
    name = models.CharField(max_length=255)
    username = models.CharField(max_length=255, unique=True)
    email = models.CharField(max_length=255, unique=True)
    password = models.CharField(max_length=255)
    contact = models.CharField(max_length=10, unique=True)

    first_name = None
    last_name = None

    USERNAME_FIELD = 'username'
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = []


# Create your models here.
class JwtTable(models.Model):
    access_token = models.CharField(max_length=255, unique=True)
    refresh_token = models.CharField(max_length=255, unique=True)


class ServeurTable(models.Model):
    name = models.CharField(max_length=255, unique=True)
    adresse_ip = models.CharField(max_length=255, unique=True)
    description = models.CharField(max_length=255)


class AppTable(models.Model):
    name = models.CharField(max_length=255)
    version = models.CharField(max_length=20, unique=True)
    type = models.CharField(max_length=255, choices=TYPE_APP_CHOICES, default="web app")
    lien = models.CharField(max_length=150, unique=True)
    port = models.CharField(max_length=4, unique=True)
    description = models.CharField(max_length=255)
    serveur = models.ForeignKey('myapi.ServeurTable', on_delete=models.CASCADE, related_name='apps', null=True)


class Metrics(models.Model):
    name = models.CharField(max_length=255, blank=False, null=False)
    value = models.CharField(max_length=255, blank=False, null=False)
    type = models.CharField(max_length=255, choices=TYPE_METRICS_CHOICES, blank=False, null=False)
    description = models.CharField(max_length=255, blank=False, null=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    application = models.ForeignKey('myapi.AppTable', on_delete=models.CASCADE, related_name='metric_apps', null=True)
    serveur = models.ForeignKey('myapi.ServeurTable', on_delete=models.CASCADE, related_name='metric_serveurs',
                                null=True)
