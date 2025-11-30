from rest_framework import serializers
from apps.journal.models import Journal
from datetime import timedelta
from django.utils.timezone import now

class MoodTrendSerializer(serializers.Serializer):
    mood = serializers.CharField()
    count = serializers.IntegerField()

class WeeklyMoodSerializer(serializers.Serializer):
    week = serializers.CharField()
    mood = serializers.CharField()
    count = serializers.IntegerField()