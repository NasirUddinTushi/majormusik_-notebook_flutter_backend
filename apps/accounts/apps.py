from django.apps import AppConfig

class AccountsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
    label = "accounts"

    def ready(self):
        # Register admin models
        from . import admin
        admin.register_admin()

        # Load signals
        import apps.accounts.signals
