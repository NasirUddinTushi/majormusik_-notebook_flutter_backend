from hashlib import sha256
from rest_framework import status
from django.db.models import Count
from django.utils.timezone import now
from apps.journal.models import Journal
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Count, Max, Min
from apps.journal.models import Journal, Mood
from datetime import datetime, date, timedelta
from rest_framework.permissions import IsAuthenticated
from .models import Achievement, UserAchievement
from django.db.models.functions import TruncDate, TruncDay, TruncWeek


class CalendarMoodAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        month = int(request.query_params.get("month", now().month))
        year = int(request.query_params.get("year", now().year))

        journals = Journal.objects.filter(user=user, created_at__month=month, created_at__year=year)

        # Get the ID of the latest journal entry for each day
        latest_entry_ids = (
            journals.annotate(date=TruncDate("created_at"))
            .values("date")
            .annotate(last_id=Max("id"))
            .values_list("last_id", flat=True)
        )

        # Fetch the full journal objects for these latest entries
        latest_journals = Journal.objects.filter(id__in=latest_entry_ids).select_related('mood').order_by('created_at')

        calendar_moods = [
            {
                "date": entry.created_at.date(),
                "mood": entry.mood.name if entry.mood else None,
                "icon_url": request.build_absolute_uri(entry.mood.icon.url) if entry.mood and entry.mood.icon else None,
            }
            for entry in latest_journals
        ]

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Calendar moods retrieved successfully",
            "calendar_moods": calendar_moods
        })

    
class SummaryStatsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        month = int(request.query_params.get("month", now().month))
        year = int(request.query_params.get("year", now().year))

        journals = Journal.objects.filter(user=user, created_at__month=month, created_at__year=year)

        # Total entries
        total_entries = journals.count()

        # Average entries per day
        daily_counts = (
            journals.annotate(day=TruncDay("created_at"))
            .values("day")
            .annotate(count=Count("id"))
        )
        avg_entries = round(sum(d["count"] for d in daily_counts) / max(1, len(daily_counts)))

        # Streak calculation
        created_dates = set(journals.values_list("created_at", flat=True).dates("created_at", "day"))
        streak = self.calculate_streak(created_dates)

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Summary statistics retrieved successfully",
            "total_entries": total_entries,
            "avg_entries": avg_entries,
            "streak": streak
        })

    def calculate_streak(self, dates):
        if not dates:
            return 0
        today = now().date()
        streak = 0
        while today in dates:
            streak += 1
            today -= timedelta(days=1)
        return streak
    
# class InsightsAPIView(APIView):
#     permission_classes = [IsAuthenticated]

#     def get(self, request):
#         user = request.user
#         month = int(request.query_params.get("month", now().month))
#         year = int(request.query_params.get("year", now().year))

#         journals = Journal.objects.filter(user=user, created_at__month=month, created_at__year=year)

#         if not journals.exists():
#             return Response({
#                 "status": status.HTTP_200_OK,
#                 "success": True,
#                 "message": "No data available",
#                 "insights": {
#                     "mood_trend": "No data available",
#                     "happiest_day": "No data available"
#                 }
#             })

#         # First insight: Compare mood trends between months
#         mood_trend = self.analyze_mood_trend(user, month, year)
        
#         # Second insight: Find the day with highest happy entries
#         happiest_day = self.find_happiest_day(journals)

#         return Response({
#             "status": status.HTTP_200_OK,
#             "success": True,
#             "message": "Insights retrieved successfully",
#             "insights": {
#                 "mood_trend": mood_trend,
#                 "happiest_day": happiest_day
#             }
#         })

#     def analyze_mood_trend(self, user, current_month, current_year):
#         """Compare current month's mood with previous month's mood"""
#         # Get current month's journals
#         current_month_journals = Journal.objects.filter(
#             user=user, 
#             created_at__month=current_month, 
#             created_at__year=current_year
#         )
        
#         # Calculate previous month
#         if current_month == 1:
#             prev_month = 12
#             prev_year = current_year - 1
#         else:
#             prev_month = current_month - 1
#             prev_year = current_year
        
#         # Get previous month's journals
#         prev_month_journals = Journal.objects.filter(
#             user=user, 
#             created_at__month=prev_month, 
#             created_at__year=prev_year
#         )
        
#         # If no previous month data, return neutral message
#         if not prev_month_journals.exists():
#             return "No previous month data available for comparison"
        
#         # Calculate mood scores for both months
#         current_score = self.calculate_mood_score(current_month_journals)
#         prev_score = self.calculate_mood_score(prev_month_journals)
        
#         # Compare scores
#         if current_score > prev_score:
#             return "Your mood has been improving over the past month"
#         else:
#             return "Your mood has been declining over the past month"
    
#     def calculate_mood_score(self, journals):
#         """Calculate a numerical score based on mood entries"""
#         # Define mood weights (positive moods get positive scores, negative moods get negative scores)
#         mood_weights = {
#             'happy': 3,
#             'grateful': 3,
#             'neutral': 0,
#             'sad': -2,
#             'angry': -3,
#         }
        
#         total_score = 0
#         total_entries = 0
        
#         for journal in journals:
#             if journal.mood:
#                 mood_name = journal.mood.name.lower()
#                 # Find the closest matching mood
#                 for mood_key, weight in mood_weights.items():
#                     if mood_key in mood_name:
#                         total_score += weight
#                         break
#                 else:
#                     # If no match found, use the mood's is_positive flag
#                     if journal.mood.is_positive:
#                         total_score += 1
#                     else:
#                         total_score -= 1
#                 total_entries += 1
        
#         # Return average score
#         return total_score / max(1, total_entries)
    
#     def find_happiest_day(self, journals):
#         """Find the day of the week with the highest number of happy mood entries"""
#         # Get all positive mood names
#         positive_moods = Mood.objects.filter(is_positive=True).values_list('name', flat=True)
        
#         # Count happy entries by day of week
#         day_counts = {}
#         weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
#         for journal in journals:
#             if journal.mood and journal.mood.name in positive_moods:
#                 day_name = journal.created_at.strftime('%A')  # Get day name
#                 day_counts[day_name] = day_counts.get(day_name, 0) + 1
        
#         if not day_counts:
#             return "No happy mood entries found"
        
#         # Find the day with the highest count
#         happiest_day = max(day_counts, key=day_counts.get)
#         return f"You tend to feel happiest on {happiest_day}s."


class InsightsAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        month = int(request.query_params.get("month", now().month))
        year = int(request.query_params.get("year", now().year))

        journals = Journal.objects.filter(user=user, created_at__month=month, created_at__year=year)

        if not journals.exists():
            return Response({
                "status": status.HTTP_200_OK,
                "success": True,
                "message": "No data available",
                "insights": {
                    "mood_trend": "No data available",
                    "happiest_day": "No data available"
                },
                "achievements": []
            })

        # --- Insights Section ---
        mood_trend = self.analyze_mood_trend(user, month, year)
        happiest_day = self.find_happiest_day(journals)

        # --- Achievements Section ---
        all_journals = Journal.objects.filter(user=user).order_by('created_at')
        created_dates = set(all_journals.values_list("created_at", flat=True).dates("created_at", "day"))
        streak = self.calculate_streak(created_dates)
        total_entries = all_journals.count()

        # Recalculate achievements
        self.calculate_achievements(request, all_journals, total_entries, streak)

        user_achievements = UserAchievement.objects.filter(user=user).select_related("achievement")
        achievements = [
            {
                "icon": request.build_absolute_uri(ua.achievement.icon.url) if ua.achievement.icon else None,
                "name": ua.achievement.name,
                "message": ua.achievement.description
            }
            for ua in user_achievements
        ]

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Insights & Achievements retrieved successfully",
            "insights": {
                "mood_trend": mood_trend,
                "happiest_day": happiest_day
            },
            "achievements": achievements
        })

    # ---------- INSIGHTS HELPERS ----------
    def analyze_mood_trend(self, user, current_month, current_year):
        current_month_journals = Journal.objects.filter(
            user=user,
            created_at__month=current_month,
            created_at__year=current_year
        )

        if current_month == 1:
            prev_month, prev_year = 12, current_year - 1
        else:
            prev_month, prev_year = current_month - 1, current_year

        prev_month_journals = Journal.objects.filter(
            user=user,
            created_at__month=prev_month,
            created_at__year=prev_year
        )

        if not prev_month_journals.exists():
            return "No previous month data available for comparison"

        current_score = self.calculate_mood_score(current_month_journals)
        prev_score = self.calculate_mood_score(prev_month_journals)

        if current_score > prev_score:
            return "Your mood has been improving over the past month"
        else:
            return "Your mood has been declining over the past month"

    def calculate_mood_score(self, journals):
        mood_weights = {
            'happy': 3,
            'grateful': 3,
            'neutral': 0,
            'sad': -2,
            'angry': -3,
        }

        total_score, total_entries = 0, 0

        for journal in journals:
            if journal.mood:
                mood_name = journal.mood.name.lower()
                for mood_key, weight in mood_weights.items():
                    if mood_key in mood_name:
                        total_score += weight
                        break
                else:
                    total_score += 1 if journal.mood.is_positive else -1
                total_entries += 1

        return total_score / max(1, total_entries)

    def find_happiest_day(self, journals):
        positive_moods = Mood.objects.filter(is_positive=True).values_list('name', flat=True)
        day_counts = {}

        for journal in journals:
            if journal.mood and journal.mood.name in positive_moods:
                day_name = journal.created_at.strftime('%A')
                day_counts[day_name] = day_counts.get(day_name, 0) + 1

        if not day_counts:
            return "No happy mood entries found"

        happiest_day = max(day_counts, key=day_counts.get)
        return f"You tend to feel happiest on {happiest_day}s."


    # ---------- ACHIEVEMENTS HELPERS ----------
    def calculate_streak(self, dates):
        if not dates:
            return 0
        today = now().date()
        streak = 0
        while today in dates:
            streak += 1
            today -= timedelta(days=1)
        return streak

    def calculate_achievements(self, request, journals, total_entries, streak):
        achievements = []

        positive_mood_names = list(Mood.objects.filter(is_positive=True).values_list("name", flat=True))
        negative_mood_names = list(Mood.objects.filter(is_positive=False).values_list("name", flat=True))

        unique_moods = journals.values("mood__id").distinct().count()
        mood_counts = journals.values("mood__name").annotate(count=Count("id"))
        positive_moods = sum(c["count"] for c in mood_counts if c["mood__name"] in positive_mood_names)
        negative_moods = sum(c["count"] for c in mood_counts if c["mood__name"] in negative_mood_names)
        total_moods = positive_moods + negative_moods
        balance_ratio = (positive_moods / total_moods * 100) if total_moods else 0

        reviewed_entries = journals.exclude(reviewed_at__isnull=True).count()
        oldest_reviewed = journals.exclude(reviewed_at__isnull=True).aggregate(oldest=Min("reviewed_at"))["oldest"]
        min_review_age = (now() - oldest_reviewed).days / 365 if oldest_reviewed else 0

        user_achievements = set(
            UserAchievement.objects.filter(user=request.user).values_list("achievement__id", flat=True)
        )

        for achievement in Achievement.objects.all():
            if achievement.id in user_achievements:
                continue

            conditions_met = True
            if achievement.entry_threshold and total_entries < achievement.entry_threshold:
                conditions_met = False
            if achievement.streak_threshold and streak < achievement.streak_threshold:
                conditions_met = False
            if achievement.min_mood_variety and unique_moods < achievement.min_mood_variety:
                conditions_met = False
            if achievement.min_positive_moods and positive_moods < achievement.min_positive_moods:
                conditions_met = False
            if achievement.balance_threshold and balance_ratio < achievement.balance_threshold:
                conditions_met = False
            if achievement.min_reviewed_entries and reviewed_entries < achievement.min_reviewed_entries:
                conditions_met = False
            if achievement.min_review_age_years and min_review_age < achievement.min_review_age_years:
                conditions_met = False
            if achievement.duration_months:
                duration_days = achievement.duration_months * 30
                recent = journals.filter(created_at__gte=now() - timedelta(days=duration_days))
                if recent.count() == 0:
                    conditions_met = False

            if achievement.name.lower() == "resilient":
                if not self.check_mood_improvement(journals):
                    conditions_met = False

            if achievement.name.lower() == "grateful heart":
                if not self.check_grateful_mood(journals):
                    conditions_met = False

            if conditions_met:
                UserAchievement.objects.get_or_create(
                    user=request.user,
                    achievement=achievement
                )
                achievements.append({
                    "icon": request.build_absolute_uri(achievement.icon.url) if achievement.icon else None,
                    "name": achievement.name,
                    "message": achievement.description
                })

        return achievements

    def check_mood_improvement(self, journals):
        negative_moods = Mood.objects.filter(is_positive=False).values_list("name", flat=True)
        positive_moods = Mood.objects.filter(is_positive=True).values_list("name", flat=True)

        stress_entries = journals.filter(mood__name__in=negative_moods).order_by("created_at")
        if not stress_entries.exists():
            return False

        last_negative = stress_entries.last().created_at
        window = last_negative + timedelta(days=14)

        return journals.filter(
            created_at__gte=last_negative,
            created_at__lte=window,
            mood__name__in=positive_moods
        ).exists()

    def check_grateful_mood(self, journals):
        today = now().date()
        for i in range(7):
            date_to_check = today - timedelta(days=i)
            if not journals.filter(
                mood__name__icontains='grateful',
                created_at__date=date_to_check
            ).exists():
                return False
        return True


class MoodTrendPieChartAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        month = int(request.query_params.get("month", now().month))
        year = int(request.query_params.get("year", now().year))

        journals = Journal.objects.filter(
            user=user,
            created_at__month=month,
            created_at__year=year
        )

        # Count moods used in journals
        pie_data = journals.values("mood__id", "mood__name").annotate(count=Count("id"))

        # Convert to dict for quick lookup
        mood_counts = {item["mood__id"]: item["count"] for item in pie_data}

        # Fetch all moods
        all_moods = Mood.objects.all()

        # Build final response (include count=0 if not present in journals)
        pie_chart = [
            {
                "mood": mood.name,
                "count": mood_counts.get(mood.id, 0)
            }
            for mood in all_moods
        ]

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Pie chart data retrieved successfully",
            "pie_chart": pie_chart
        })


class AchievementAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        all_journals = Journal.objects.filter(user=user).order_by('created_at')
        created_dates = set(all_journals.values_list("created_at", flat=True).dates("created_at", "day"))
        streak = self.calculate_streak(created_dates)
        total_entries = all_journals.count()

        # Recalculate and create any new achievements
        self.calculate_achievements(request, all_journals, total_entries, streak)

        # Now fetch all UserAchievements to return
        user_achievements = UserAchievement.objects.filter(user=user).select_related("achievement")

        achievements = [
            {
                "icon": request.build_absolute_uri(ua.achievement.icon.url) if ua.achievement.icon else None,
                "name": ua.achievement.name,
                "message": ua.achievement.description
            }
            for ua in user_achievements
        ]

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Achievements retrieved successfully",
            "achievements": achievements
        })

    def calculate_streak(self, dates):
        if not dates:
            return 0
        today = now().date()
        streak = 0
        while today in dates:
            streak += 1
            today -= timedelta(days=1)
        return streak

    def calculate_achievements(self, request, journals, total_entries, streak):
        achievements = []

        positive_mood_names = list(Mood.objects.filter(is_positive=True).values_list("name", flat=True))
        negative_mood_names = list(Mood.objects.filter(is_positive=False).values_list("name", flat=True))

        unique_moods = journals.values("mood__id").distinct().count()

        mood_counts = journals.values("mood__name").annotate(count=Count("id"))
        positive_moods = sum(c["count"] for c in mood_counts if c["mood__name"] in positive_mood_names)
        negative_moods = sum(c["count"] for c in mood_counts if c["mood__name"] in negative_mood_names)
        total_moods = positive_moods + negative_moods
        balance_ratio = (positive_moods / total_moods * 100) if total_moods else 0

        reviewed_entries = journals.exclude(reviewed_at__isnull=True).count()
        oldest_reviewed = journals.exclude(reviewed_at__isnull=True).aggregate(oldest=Min("reviewed_at"))["oldest"]
        min_review_age = (now() - oldest_reviewed).days / 365 if oldest_reviewed else 0

        user_achievements = set(
            UserAchievement.objects.filter(user=request.user).values_list("achievement__id", flat=True)
        )

        for achievement in Achievement.objects.all():
            if achievement.id in user_achievements:
                continue  # Skip already achieved
            conditions_met = True

            if achievement.entry_threshold and total_entries < achievement.entry_threshold:
                conditions_met = False
            if achievement.streak_threshold and streak < achievement.streak_threshold:
                conditions_met = False
            if achievement.min_mood_variety and unique_moods < achievement.min_mood_variety:
                conditions_met = False
            if achievement.min_positive_moods and positive_moods < achievement.min_positive_moods:
                conditions_met = False
            if achievement.balance_threshold and balance_ratio < achievement.balance_threshold:
                conditions_met = False
            if achievement.min_reviewed_entries and reviewed_entries < achievement.min_reviewed_entries:
                conditions_met = False
            if achievement.min_review_age_years and min_review_age < achievement.min_review_age_years:
                conditions_met = False
            if achievement.duration_months:
                duration_days = achievement.duration_months * 30
                recent = journals.filter(created_at__gte=now() - timedelta(days=duration_days))
                if recent.count() == 0:
                    conditions_met = False

            # Custom check for mood improvement ("resilient")
            if achievement.name.lower() == "resilient":
                if not self.check_mood_improvement(journals):
                    conditions_met = False
            # Custom check for gratitude streak ("grateful heart")
            if achievement.name.lower() == "grateful heart":
                if not self.check_grateful_mood(journals):
                    conditions_met = False

            if conditions_met:
                print(f"✓ Awarding achievement: {achievement.name}")
                UserAchievement.objects.get_or_create(
                    user=request.user,
                    achievement=achievement
                )
                achievements.append({
                    "icon": request.build_absolute_uri(achievement.icon.url) if achievement.icon else None,
                    "name": achievement.name,
                    "message": achievement.description
                })
            else:
                print(f"✗ Skipping: {achievement.name}")

        return achievements

    def check_mood_improvement(self, journals):
        negative_moods = Mood.objects.filter(is_positive=False).values_list("name", flat=True)
        positive_moods = Mood.objects.filter(is_positive=True).values_list("name", flat=True)

        stress_entries = journals.filter(mood__name__in=negative_moods).order_by("created_at")

        if not stress_entries.exists():
            return False

        last_negative = stress_entries.last().created_at
        # Look within 2 weeks after last negative
        window = last_negative + timedelta(days=14)

        return journals.filter(
            created_at__gte=last_negative,
            created_at__lte=window,
            mood__name__in=positive_moods
        ).exists()

    def check_grateful_mood(self, journals):
        # Check if user has logged grateful mood for 7 consecutive days
        today = now().date()
        for i in range(7):
            date_to_check = today - timedelta(days=i)
            if not journals.filter(
                mood__name__icontains='grateful',
                created_at__date=date_to_check
            ).exists():
                return False
        return True
