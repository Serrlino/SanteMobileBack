from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Role, Workspace, Admin, SuperAdmin

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["username","email","primary_role","is_active","date_joined"]
    list_filter = ["is_active","is_staff"]
    fieldsets = BaseUserAdmin.fieldsets + (
        ("SantéMobile", {"fields": ("gender","birthdate")}),
    )

admin.site.register(Role)
admin.site.register(Workspace)
admin.site.register(Admin)
admin.site.register(SuperAdmin)