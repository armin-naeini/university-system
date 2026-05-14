from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('student', 'دانشجو'),
        ('professor', 'استاد'),
        ('admin', 'مدیر'),
    )

    user_type = models.CharField(
        max_length=10,
        choices=USER_TYPE_CHOICES,
        verbose_name='نوع کاربر'
    )
    national_id = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='کد ملی'
    )

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربران'

    def __str__(self):
        return f"{self.get_full_name()} ({self.get_user_type_display()})"