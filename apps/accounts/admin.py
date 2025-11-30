from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from unfold.admin import ModelAdmin
from django.apps import apps


def register_admin():
    from project.admin_site import custom_admin_site

    CustomUser = apps.get_model("accounts", "CustomUser")

    class CustomUserAdmin(ModelAdmin, UserAdmin):
        list_display = (
            "avatar_preview",
            "email",
            "first_name",
            "last_name",
            "is_staff",
            "is_active",
            "date_joined",
        )
        search_fields = ("email", "first_name", "last_name")
        ordering = ("-date_joined",)
        readonly_fields = ("date_joined", "last_login")

        fieldsets = (
            ("User Info", {
                "fields": ("first_name", "last_name", "email", "avatar", "password")
            }),
            ("Permissions", {
                "fields": ("is_active", "is_staff", "groups", "user_permissions")
            }),
            ("Important Dates", {
                "fields": ("date_joined", "last_login")
            }),
        )

        add_fieldsets = (
            (None, {
                "classes": ("wide",),
                "fields": ("email", "first_name", "last_name",
                           "password1", "password2", "avatar"),
            }),
        )

        def avatar_preview(self, obj):
            if not obj.avatar:
                return "-"
            return format_html(
                "<img src='{}' style='height:32px;width:32px;border-radius:50%;object-fit:cover;'/>",
                obj.avatar.url
            )

    custom_admin_site.register(CustomUser, CustomUserAdmin)
