from django.db import models
from apps.accounts.models import CustomUser


from django.db import models

from django.db import models

class Achievement(models.Model):
    TYPE_CHOICES = [
        ("entry", "Entry-Based"),
        ("streak", "Streak-Based"),
        ("emotion", "Emotion-Based"),
        ("memory", "Memory-Based"),
    ]

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="Achievement Title",
        help_text="Give this achievement a short and unique name (e.g., 'Time Traveler')."
    )

    icon = models.ImageField(
        upload_to="achievement_icons/",
        blank=True,
        null=True,
        verbose_name="Achievement Icon",
        help_text="Upload an image icon to represent this achievement visually."
    )

    description = models.TextField(
        verbose_name="Description",
        help_text="Explain when and how a user will earn this achievement."
    )

    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        verbose_name="Type of Achievement",
        help_text="Choose what kind of condition this achievement depends on."
    )

    # Entry-Based Achievements (e.g., complete 10 journal entries)
    entry_threshold = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Total Entries Required",
        help_text="How many total journal entries are needed to unlock this? Leave blank if not used."
    )

    # Streak-Based Achievements (e.g., journal 7 days in a row)
    streak_threshold = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Streak Days Required",
        help_text="How many **consecutive days** must a user write journals? Leave blank if not used."
    )

    # Emotion-Based Achievements (based on mood variety or positivity)
    min_mood_variety = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Different Moods Required",
        help_text="How many different moods (happy, sad, etc.) must be used? Leave blank if not used."
    )

    min_positive_moods = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Positive Mood Entries Required",
        help_text="How many times must the user log a positive mood? Leave blank if not used."
    )

    balance_threshold = models.FloatField(
        blank=True,
        null=True,
        verbose_name="Mood Balance Ratio",
        help_text="Optional: Set a balance between positive and negative moods. (e.g., 40–60%)."
    )

    # Memory-Based Achievements (e.g., reviewing old entries)
    min_reviewed_entries = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Number of Reviews Needed",
        help_text="How many old journal entries must be reviewed? Leave blank if not used."
    )

    min_review_age_years = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Age of Entries to Review (in Years)",
        help_text="How old (in years) should the reviewed entries be? Leave blank if not used."
    )

    # Optional Duration Filter
    duration_months = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name="Within How Many Months?",
        help_text="Apply this achievement logic only within a specific number of recent months. Leave blank for all time."
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name



class UserAchievement(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='achievements')
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'achievement')
