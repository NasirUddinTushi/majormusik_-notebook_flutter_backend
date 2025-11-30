from django.apps import AppConfig

class SupportCenterConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.support_center"
    label = "support_center"

    def ready(self):
        from . import admin
        admin.register_admin()
