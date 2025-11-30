from unfold.admin import ModelAdmin
from django.apps import apps


def register_admin():
    from project.admin_site import custom_admin_site

    Achievement = apps.get_model("analytics", "Achievement")
    UserAchievement = apps.get_model("analytics", "UserAchievement")

    class AchievementAdmin(ModelAdmin):
        list_display = (
            'name', 'type', 'description', 'entry_threshold',
            'streak_threshold', 'min_mood_variety', 'min_positive_moods',
            'balance_threshold', 'min_reviewed_entries',
            'min_review_age_years', 'created_at', 'updated_at'
        )
        search_fields = ('name', 'description')
        list_filter = ('type',)
        ordering = ('-created_at',)

    class UserAchievementAdmin(ModelAdmin):
        list_display = ('user', 'achievement', 'unlocked_at')
        search_fields = ('user__email', 'achievement__name')
        ordering = ('-unlocked_at',)

    custom_admin_site.register(Achievement, AchievementAdmin)
    custom_admin_site.register(UserAchievement, UserAchievementAdmin)
