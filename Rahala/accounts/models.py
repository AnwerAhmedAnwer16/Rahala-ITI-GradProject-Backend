from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone

# Create your models here.
class CustomUserManager(BaseUserManager):
    def create_user(self, email, username, password = None, **extra_fileds):
        if not email:
            raise ValueError "User Must Has an Email"
        email = self.normalize_email(email)
        user = self.model(email = email, username = username, **extra_fileds)
        user.set_password(password)
        user.save(using=self.db)
        return user
