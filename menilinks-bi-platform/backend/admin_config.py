"""
Custom Django Admin Configuration
Organizes admin interface for better usability
"""

from django.contrib import admin
from django.contrib.auth.models import Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.contrib.sites.models import Site
from django.contrib.redirects.models import Redirect
from django.contrib.flatpages.models import FlatPage
from django.contrib.contenttypes.models import ContentType
from django.contrib.sessions.models import Session
from django_celery_beat.models import (
    PeriodicTask, IntervalSchedule, CrontabSchedule, 
    SolarSchedule, ClockedSchedule
)
from django_celery_results.models import TaskResult, GroupResult
from rest_framework.authtoken.models import Token
from django_otp.models import Device
from django_otp.plugins.otp_totp.models import TOTPDevice
from django_otp.plugins.otp_static.models import StaticDevice


# Note: Group is re-registered in accounts.admin with better organization
admin.site.unregister(Site)
admin.site.unregister(Redirect)
admin.site.unregister(FlatPage)
admin.site.unregister(ContentType)
admin.site.unregister(Session)
admin.site.unregister(PeriodicTask)
admin.site.unregister(IntervalSchedule)
admin.site.unregister(CrontabSchedule)
admin.site.unregister(SolarSchedule)
admin.site.unregister(ClockedSchedule)
admin.site.unregister(TaskResult)
admin.site.unregister(GroupResult)
admin.site.unregister(Token)
admin.site.unregister(Device)
admin.site.unregister(TOTPDevice)
admin.site.unregister(StaticDevice)

# Customize admin site header and title
admin.site.site_header = "Menilinks Mining BI Administration"
admin.site.site_title = "Menilinks Mining BI Admin"
admin.site.index_title = "Welcome to Menilinks Mining BI Administration"
