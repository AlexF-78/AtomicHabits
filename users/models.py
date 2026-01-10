from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    telegram_chat_id = models.CharField(max_length=100, blank=True, null=True, verbose_name='Telegram Chat ID')
    phone = models.CharField(max_length=20, blank=True, null=True, verbose_name='Телефон')

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return self.email
