from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User
@admin.register(User)
class WmsUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("WMS role", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (("WMS role", {"fields": ("role",)}),)
