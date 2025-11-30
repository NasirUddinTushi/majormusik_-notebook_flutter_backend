from django.apps import AppConfig

class JournalConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.journal"
    label = "journal"

    def ready(self):
        from . import admin
        admin.register_admin()
