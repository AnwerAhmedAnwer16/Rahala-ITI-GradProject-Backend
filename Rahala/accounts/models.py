from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone

# Create your models here.
class CustomUserManager(BaseUserManager):
    def create_user(self, email, username, password = None, **extra_fileds):
        if not email:
            raise ValueError ('User Must Has an Email')
        email = self.normalize_email(email)
        user = self.model(email = email, username = username, **extra_fileds)
        user.set_password(password)
        user.save(using=self.db)
        return user
    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, username, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField('Email', unique = True)
    username = models.CharField('username', max_length = 20, unique = True)
    date_joined = models.DateTimeField('date joind', default = timezone.now)
    is_active = models.BooleanField('active', default = True)
    is_staff = models.BooleanField('staff', default = False)
    is_verified = models.BooleanField('verified', default = False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    # REQUIRED_FIELDS = [username]

    def __str__(self):
        return self.username

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete = models.CASCADE, related_name = 'profile')
    first_name = models.CharField('first name', max_length = 15, blank = True)
    last_name = models.CharField('last name', max_length = 15 , blank = True)
    bio = models.TextField('bio', blank = True)
    avatar = models.ImageField('avatar',  upload_to= 'avatars/', blank = True)
    country = models.CharField('country', max_length = 20 , blank = True)
    gender = models.CharField('gender', max_length = 20, choices = [('M','male'),('F','female')])
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
