"""
Configuración para PRODUCCIÓN del sistema de gestión de préstamos.
"""

from .settings import *

DEBUG = False  
SECRET_KEY = 'TU_CLAVE_SECRETA_SUPER_SEGURA_AQUI'  

ALLOWED_HOSTS = [
    'tu-dominio.com',
    'www.tu-dominio.com',
    'api.tu-dominio.com',
]


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'db_prestamos_prod',
        'USER': 'usuario_prod',
        'PASSWORD': 'password_super_seguro',
        'HOST': 'localhost', 
        'PORT': '5432',
        'OPTIONS': {
            'sslmode': 'require',  
        }
    }
}
STATIC_URL = '/static/'
STATIC_ROOT = '/var/www/prestamos/static/' 

MEDIA_URL = '/media/'
MEDIA_ROOT = '/var/www/prestamos/media/'


SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'ERROR',
            'class': 'logging.FileHandler',
            'filename': '/var/log/django/prestamos.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}


EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.tu-servidor.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'noreply@tu-dominio.com'
EMAIL_HOST_PASSWORD = 'tu_password_email'


CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

SESSION_COOKIE_AGE = 3600 
FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880
DATA_UPLOAD_MAX_MEMORY_SIZE = 5242880  
