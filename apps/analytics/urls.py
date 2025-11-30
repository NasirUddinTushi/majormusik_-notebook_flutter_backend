from django.urls import path
from .views import CalendarMoodAPIView, SummaryStatsAPIView, InsightsAPIView, AchievementAPIView, MoodTrendPieChartAPIView


urlpatterns = [
    path('calendar-moods/', CalendarMoodAPIView.as_view(), name='calendar-moods'),
    path('summary-stats/', SummaryStatsAPIView.as_view(), name='summary-stats'),
    path('insights/', InsightsAPIView.as_view(), name='insights'),
    path('achievements/', AchievementAPIView.as_view(), name='achievements'),
    path("mood-trends/pie/", MoodTrendPieChartAPIView.as_view(), name="mood-trend-pie"),
]
