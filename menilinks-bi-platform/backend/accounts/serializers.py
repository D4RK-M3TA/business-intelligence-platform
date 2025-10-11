"""
Serializers for accounts app
"""
from rest_framework import serializers
from django.contrib.auth.models import User, Group, Permission
from .models import UserProfile, UserActivity, UserSession
from django.conf import settings
from django.core.validators import validate_email as django_validate_email
from django.core.exceptions import ValidationError as DjangoValidationError
import re
import socket
try:
    import dns.resolver  # type: ignore
    DNSPY_AVAILABLE = True
except Exception:
    DNSPY_AVAILABLE = False


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'is_active', 'date_joined']
        read_only_fields = ['id', 'date_joined']

    def validate_email(self, value: str) -> str:
        """Validate email and disallow bogus/temporary domains.
        Rules:
        - Must pass Django email validator
        - Domain must have a dot and valid TLD-looking pattern
        - Domain must not be in a known disposable/bogus blocklist
        - Optional allowlist via settings.VALID_EMAIL_DOMAINS_ALLOWLIST
        - Try a lightweight DNS presence check (A/AAAA) to avoid obvious fakes
        """
        if not value:
            return value
        email = value.strip().lower()
        # Basic syntax validation
        try:
            django_validate_email(email)
        except DjangoValidationError:
            raise serializers.ValidationError('Invalid email format')

        try:
            local, domain = email.rsplit('@', 1)
        except ValueError:
            raise serializers.ValidationError('Invalid email format')

        # Allowlist (if configured)
        allowlist = getattr(settings, 'VALID_EMAIL_DOMAINS_ALLOWLIST', None)
        if allowlist and domain not in allowlist:
            raise serializers.ValidationError('Email domain is not allowed')

        # Blocklist of disposable/bogus domains
        blocklist = set(getattr(settings, 'BLOCKED_EMAIL_DOMAINS', [])) or {
            'example.com','example.org','example.net','test.com','test.org','invalid','localhost',
            'mailinator.com','yopmail.com','10minutemail.com','tempmail.com','guerrillamail.com',
            'trashmail.com','fakeinbox.com','dispostable.com','getnada.com'
        }
        if domain in blocklist:
            raise serializers.ValidationError('Disposable or invalid email domain is not permitted')

        # TLD pattern sanity check (must contain a dot and valid characters)
        if '.' not in domain or not re.match(r'^[A-Za-z0-9.-]+\.[A-Za-z]{2,}$', domain):
            raise serializers.ValidationError('Email domain appears invalid')

        # Require the second-level domain (before TLD) to contain at least one letter
        # This blocks entries like "44.ss" while allowing valid numeric-containing names
        try:
            sld = domain.split('.')[-2]
        except Exception:
            sld = ''
        if not re.match(r'^(?=.*[A-Za-z])[A-Za-z0-9-]{1,63}$', sld or ''):
            raise serializers.ValidationError('Email domain appears invalid (second-level domain must contain a letter)')

        # Prefer MX record check (most reliable for email domains)
        dns_ok = False
        if DNSPY_AVAILABLE:
            try:
                answers = dns.resolver.resolve(domain, 'MX')  # noqa
                dns_ok = len(answers) > 0
            except Exception:
                dns_ok = False
        # Fallback to A/AAAA presence when dnspython unavailable
        if not dns_ok:
            try:
                socket.getaddrinfo(domain, None)
                dns_ok = True
            except Exception:
                dns_ok = False
        if not dns_ok and not getattr(settings, 'ALLOW_EMAIL_WITHOUT_DNS', False):
            raise serializers.ValidationError('Email domain does not have valid MX/A DNS records')

        return email

    def create(self, validated_data):
        # Normalize email to lowercase
        if 'email' in validated_data and validated_data['email']:
            validated_data['email'] = validated_data['email'].lower()
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if 'email' in validated_data and validated_data['email']:
            validated_data['email'] = validated_data['email'].lower()
        return super().update(instance, validated_data)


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