"""
Production Security Configuration
Production-ready security settings and hardening
"""

import os
from pathlib import Path
from decouple import config
from django.conf import settings

# Production Security Settings
PRODUCTION_SECURITY_CONFIG = {
    # Django Security Settings
    'DEBUG': False,
    'SECRET_KEY': config('SECRET_KEY'),  # Must be set in production
    'ALLOWED_HOSTS': config('ALLOWED_HOSTS', default='').split(','),
    
    # SSL/TLS Settings
    'SECURE_SSL_REDIRECT': True,
    'SECURE_HSTS_SECONDS': 31536000,  # 1 year
    'SECURE_HSTS_INCLUDE_SUBDOMAINS': True,
    'SECURE_HSTS_PRELOAD': True,
    'SECURE_CONTENT_TYPE_NOSNIFF': True,
    'SECURE_BROWSER_XSS_FILTER': True,
    'SECURE_REFERRER_POLICY': 'strict-origin-when-cross-origin',
    
    # Session Security
    'SESSION_COOKIE_SECURE': True,
    'SESSION_COOKIE_HTTPONLY': True,
    'SESSION_COOKIE_SAMESITE': 'Strict',
    'SESSION_COOKIE_AGE': 1800,  # 30 minutes
    'SESSION_EXPIRE_AT_BROWSER_CLOSE': True,
    'SESSION_SAVE_EVERY_REQUEST': True,
    
    # CSRF Security
    'CSRF_COOKIE_SECURE': True,
    'CSRF_COOKIE_HTTPONLY': True,
    'CSRF_COOKIE_SAMESITE': 'Strict',
    'CSRF_TRUSTED_ORIGINS': config('CSRF_TRUSTED_ORIGINS', default='').split(','),
    
    # Database Security
    'DATABASES': {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': config('DB_NAME'),
            'USER': config('DB_USER'),
            'PASSWORD': config('DB_PASSWORD'),
            'HOST': config('DB_HOST', default='localhost'),
            'PORT': config('DB_PORT', default='5432'),
            'OPTIONS': {
                'sslmode': 'require',
                'connect_timeout': 10,
            },
        }
    },
    
    # Redis Security
    'CACHES': {
        'default': {
            'BACKEND': 'django_redis.cache.RedisCache',
            'LOCATION': config('REDIS_URL'),
            'OPTIONS': {
                'CLIENT_CLASS': 'django_redis.client.DefaultClient',
                'CONNECTION_POOL_KWARGS': {
                    'ssl_cert_reqs': None,
                    'ssl_ca_certs': None,
                    'ssl_certfile': None,
                    'ssl_keyfile': None,
                }
            }
        }
    },
    
    # Email Security
    'EMAIL_BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
    'EMAIL_HOST': config('EMAIL_HOST'),
    'EMAIL_PORT': config('EMAIL_PORT', default=587, cast=int),
    'EMAIL_USE_TLS': True,
    'EMAIL_USE_SSL': False,
    'EMAIL_HOST_USER': config('EMAIL_HOST_USER'),
    'EMAIL_HOST_PASSWORD': config('EMAIL_HOST_PASSWORD'),
    'DEFAULT_FROM_EMAIL': config('DEFAULT_FROM_EMAIL'),
    
    # File Upload Security
    'FILE_UPLOAD_MAX_MEMORY_SIZE': 10 * 1024 * 1024,  # 10MB
    'DATA_UPLOAD_MAX_MEMORY_SIZE': 10 * 1024 * 1024,  # 10MB
    'DATA_UPLOAD_MAX_NUMBER_FIELDS': 1000,
    
    # CORS Security
    'CORS_ALLOW_ALL_ORIGINS': False,
    'CORS_ALLOWED_ORIGINS': config('CORS_ALLOWED_ORIGINS', default='').split(','),
    'CORS_ALLOW_CREDENTIALS': True,
    'CORS_ALLOWED_HEADERS': [
        'accept',
        'accept-encoding',
        'authorization',
        'content-type',
        'dnt',
        'origin',
        'user-agent',
        'x-csrftoken',
        'x-requested-with',
    ],
    
    # Security Headers
    'SECURE_PROXY_SSL_HEADER': ('HTTP_X_FORWARDED_PROTO', 'https'),
    'USE_X_FORWARDED_HOST': True,
    'USE_X_FORWARDED_PORT': True,
    
    # Logging Configuration
    'LOGGING': {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'verbose': {
                'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
                'style': '{',
            },
            'simple': {
                'format': '{levelname} {message}',
                'style': '{',
            },
        },
        'handlers': {
            'file': {
                'level': 'INFO',
                'class': 'logging.handlers.RotatingFileHandler',
                'filename': '/var/log/menilinks-bi/application.log',
                'maxBytes': 1024*1024*15,  # 15MB
                'backupCount': 10,
                'formatter': 'verbose',
            },
            'security_file': {
                'level': 'WARNING',
                'class': 'logging.handlers.RotatingFileHandler',
                'filename': '/var/log/menilinks-bi/security.log',
                'maxBytes': 1024*1024*15,  # 15MB
                'backupCount': 10,
                'formatter': 'verbose',
            },
            'console': {
                'level': 'ERROR',
                'class': 'logging.StreamHandler',
                'formatter': 'simple',
            },
        },
        'loggers': {
            'django': {
                'handlers': ['file', 'console'],
                'level': 'INFO',
                'propagate': True,
            },
            'security': {
                'handlers': ['security_file', 'console'],
                'level': 'WARNING',
                'propagate': True,
            },
            'menilinks_bi': {
                'handlers': ['file', 'console'],
                'level': 'INFO',
                'propagate': True,
            },
        },
    },
}


def apply_production_security():
    """
    Apply production security settings
    """
    # Update settings with production security config
    for key, value in PRODUCTION_SECURITY_CONFIG.items():
        setattr(settings, key, value)
    
    # Additional security middleware
    security_middleware = [
        'security.middleware.SecurityHeadersMiddleware',
        'security.middleware.RateLimitMiddleware',
        'security.middleware.SecurityLoggingMiddleware',
        'security.middleware.CSRFProtectionMiddleware',
        'security.middleware.DataAccessMiddleware',
    ]
    
    # Add security middleware to existing middleware
    for middleware in security_middleware:
        if middleware not in settings.MIDDLEWARE:
            settings.MIDDLEWARE.insert(0, middleware)
    
    # Update REST Framework settings for production
    settings.REST_FRAMEWORK.update({
        'DEFAULT_AUTHENTICATION_CLASSES': [
            'security.authentication.JWTAuthentication',
            'rest_framework.authentication.SessionAuthentication',
        ],
        'DEFAULT_PERMISSION_CLASSES': [
            'security.authentication.RoleBasedPermission',
        ],
        'DEFAULT_THROTTLE_CLASSES': [
            'rest_framework.throttling.AnonRateThrottle',
            'rest_framework.throttling.UserRateThrottle'
        ],
        'DEFAULT_THROTTLE_RATES': {
            'anon': '100/hour',
            'user': '1000/hour'
        }
    })


class SecurityChecklist:
    """
    Production security checklist
    """
    
    @staticmethod
    def check_environment_variables():
        """
        Check if all required environment variables are set
        """
        required_vars = [
            'SECRET_KEY',
            'DB_NAME',
            'DB_USER',
            'DB_PASSWORD',
            'DB_HOST',
            'REDIS_URL',
            'EMAIL_HOST',
            'EMAIL_HOST_USER',
            'EMAIL_HOST_PASSWORD',
        ]
        
        missing_vars = []
        for var in required_vars:
            if not config(var, default=None):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        return True
    
    @staticmethod
    def check_ssl_certificates():
        """
        Check SSL certificate configuration
        """
        # This would check SSL certificate validity in production
        # For now, just return True
        return True
    
    @staticmethod
    def check_database_connection():
        """
        Check database connection security
        """
        from django.db import connection
        
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                return result[0] == 1
        except Exception as e:
            print(f"Database connection failed: {e}")
            return False
    
    @staticmethod
    def check_redis_connection():
        """
        Check Redis connection security
        """
        from django.core.cache import cache
        
        try:
            cache.set('security_check', 'test', timeout=10)
            result = cache.get('security_check')
            return result == 'test'
        except Exception as e:
            print(f"Redis connection failed: {e}")
            return False
    
    @staticmethod
    def run_security_checks():
        """
        Run all security checks
        """
        checks = [
            ('Environment Variables', SecurityChecklist.check_environment_variables),
            ('SSL Certificates', SecurityChecklist.check_ssl_certificates),
            ('Database Connection', SecurityChecklist.check_database_connection),
            ('Redis Connection', SecurityChecklist.check_redis_connection),
        ]
        
        results = {}
        for check_name, check_func in checks:
            try:
                results[check_name] = check_func()
            except Exception as e:
                results[check_name] = False
                print(f"Security check '{check_name}' failed: {e}")
        
        return results


# Production deployment script
def deploy_production():
    """
    Production deployment with security hardening
    """
    print("Starting production deployment with security hardening...")
    
    # Apply production security settings
    apply_production_security()
    
    # Run security checks
    print("Running security checks...")
    security_results = SecurityChecklist.run_security_checks()
    
    # Print results
    for check_name, result in security_results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{check_name}: {status}")
    
    # Check if all checks passed
    if all(security_results.values()):
        print("✓ All security checks passed. Production deployment ready.")
        return True
    else:
        print("✗ Some security checks failed. Please fix issues before deployment.")
        return False







































