from rest_framework import serializers
from .models import User, Profile
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

class UserSerializer(serializers.ModelSerializer):
    class meta:
        model = User
        fields = ['id', 'email', 'username', 'date_joined', 'is_verified']
        read_only_fields = ['id', 'date_joined', 'is_verified']

class ProfileSerialzer(serializers.ModelSerializer):
    class meta:
        model = Profile
        fields = '__all__'
        read_only_fields = ['user']
        
class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['email'] = user.email
        token['is_verified'] = user.is_verified
        return token