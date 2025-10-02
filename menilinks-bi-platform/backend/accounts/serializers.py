"""
Serializers for accounts app
"""
from rest_framework import serializers
from django.contrib.auth.models import User, Group, Permission
from .models import UserProfile, UserActivity, UserSession


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_active', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class RoleSerializer(serializers.ModelSerializer):
    """
    Serializer for Group (Role) model
    """
    class Meta:
        model = Group
        fields = ['id', 'name', 'permissions']


class PermissionSerializer(serializers.ModelSerializer):
    """
    Serializer for Permission model
    """
    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename', 'content_type']


class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for UserProfile model
    """
    class Meta:
        model = UserProfile
        fields = '__all__'


class UserActivitySerializer(serializers.ModelSerializer):
    """
    Serializer for UserActivity model
    """
    class Meta:
        model = UserActivity
        fields = '__all__'


class UserSessionSerializer(serializers.ModelSerializer):
    """
    Serializer for UserSession model
    """
    class Meta:
        model = UserSession
        fields = '__all__'