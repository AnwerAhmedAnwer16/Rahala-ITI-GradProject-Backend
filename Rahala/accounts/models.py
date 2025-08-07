from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from .utils import generate_unique_filename, generate_username_from_email 
from django.core.validators import RegexValidator 

# Create your models here.
class CustomUserManager(BaseUserManager):
    def create_user(self, email, username=None, password=None, **extra_fields):
        if not email:
            raise ValueError ('User Must Has an Email')
        email = self.normalize_email(email)
        
        if username is None:
            username = generate_username_from_email(email)
            counter = 1
            original_username = username
            while User.objects.filter(username=username).exists():
                username = f"{original_username}{counter}"
                counter += 1

        user = self.model(email = email, username = username, **extra_fields)
        user.set_password(password)
        user.save(using=self.db)
        return user

    def create_superuser(self, email, username=None, password=None, **extra_fields):
            extra_fields.setdefault("is_staff", True)
            extra_fields.setdefault("is_superuser", True)
            extra_fields.setdefault("is_verified", True) 

            if extra_fields.get("is_staff") is not True:
                raise ValueError("Superuser must have is_staff=True.")
            if extra_fields.get("is_superuser") is not True:
                raise ValueError("Superuser must have is_superuser=True.")

            if username is None:
                username = generate_username_from_email(email)
                counter = 1
                original_username = username
                while User.objects.filter(username=username).exists():
                    username = f"{original_username}{counter}"
                    counter += 1

            return self.create_user(email, username, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField('Email', unique = True)
    username = models.CharField(
        'username', 
        max_length = 20, 
        unique = True,
        validators=[
            RegexValidator(
                regex='^[a-zA-Z0-9_-]+$',
                message='Username can only contain letters, numbers, underscores, and hyphens.',
                code='invalid_username'
            )
        ]
    )
    date_joined = models.DateTimeField('date joind', default = timezone.now)
    is_active = models.BooleanField('active', default = True)
    is_staff = models.BooleanField('staff', default = False)
    is_verified = models.BooleanField('verified', default = False)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = [] 

    def __str__(self):
        return self.username

def avatar_upload_path(instance, filename):
    return f'avatars/{instance.user.id}/{generate_unique_filename(instance, filename)}'

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete = models.CASCADE, related_name = 'profile')
    first_name = models.CharField('first name', max_length = 15, blank = True)
    last_name = models.CharField('last name', max_length = 15 , blank = True)
    bio = models.TextField('bio', blank = True)
    avatar = models.ImageField('avatar',  upload_to= avatar_upload_path, blank = True)
    country = models.CharField('country', max_length = 20 , blank = True)
    gender = models.CharField('gender', max_length = 20, choices = [('M','male'),('F','female')])
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
