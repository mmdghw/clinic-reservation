from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        USER = 'USER', 'کاربر'
        ADMIN = 'ADMIN', 'مدیر'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.USER,
        verbose_name='نقش کاربر'
    )

    phone = models.CharField(
        max_length=15,
        blank=True,
        verbose_name='شماره تلفن'
    )

    def __str__(self):
        return self.username
    