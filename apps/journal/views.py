from django.db.models import Q, Count, F, Exists, OuterRef
from django.db.models.functions import Lower
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, serializers
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from datetime import datetime, date, timedelta
from hashlib import sha256
from django.utils.timezone import now

from apps.analytics.views import AchievementAPIView
from apps.analytics.models import UserAchievement

from .models import Journal, Tags, Mood, JournalImage, JournalDocument, JournalAudio, Bookmark, DailyQuote
from .serializers import (
    JournalSerializer,
    TagsSerializer,
    ModeSerializer,
    JournalImageSerializer,
    JournalDocumentSerializer,
    JournalAudioSerializer,
)


MAX_AUDIO_SIZE = 100 * 1024 * 1024
ALLOWED_AUDIO_CT = {
    "audio/mpeg", "audio/mp4", "audio/x-m4a",
    "audio/wav", "audio/x-wav", "audio/ogg", "audio/webm"
}

def format_journal(journal):
    voices_qs = journal.audios.all()
    return {
        "id": journal.id,
        "title": journal.title,
        "description": journal.description,
        "status": journal.status,
        "mood": {
            "id": journal.mood.id if journal.mood else None,
            "name": journal.mood.name if journal.mood else None,
            "icon": journal.mood.icon.url if (journal.mood and journal.mood.icon) else None,
        },
        "tags": [{"id": tag.id, "name": tag.name} for tag in journal.tags.all()],
        "created_at": journal.created_at,
        "images": [img.image.url for img in journal.images.all()],
        "documents": [doc.document.url for doc in journal.documents.all()],
        "voices": [{"id": v.id, "url": v.audio.url} for v in voices_qs],
        "is_bookmarked": getattr(journal, "is_bookmarked", False),
    }


class JournalListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request, pk=None):
        if pk:
            journal_qs = (
                Journal.objects
                .filter(pk=pk, user=request.user)
                .select_related("mood", "user")
                .prefetch_related("tags", "images", "documents", "audios")
                .annotate(
                    is_bookmarked=Exists(
                        Bookmark.objects.filter(user=request.user, journal_id=OuterRef("pk"))
                    )
                )
            )
            journal = get_object_or_404(journal_qs)
            data = format_journal(journal)
            return Response(
                {"success": True, "message": "Journal detail fetched successfully", "data": data},
                status=status.HTTP_200_OK
            )

        journals = Journal.objects.filter(user=request.user)

        # Filters
        mood = request.query_params.get("mood")
        tags = request.query_params.getlist("tags") or []
        search = request.query_params.get("search")
        ordering = request.query_params.get("ordering") or "Newest"
        tags_mode = (request.query_params.get("tags_mode") or "any").lower()

        # allow CSV for tags
        if len(tags) == 1 and "," in tags[0]:
            tags = [t.strip() for t in tags[0].split(",") if t.strip()]

        if mood:
            journals = journals.filter(mood__name__iexact=mood)

        if tags:
            if tags_mode == "all":
                journals = (
                    journals.filter(tags__name__in=tags)
                            .annotate(_tag_hits=Count("tags", filter=Q(tags__name__in=tags), distinct=True))
                            .filter(_tag_hits=len(tags))
                )
            else:
                journals = journals.filter(tags__name__in=tags).distinct()

        if search:
            journals = journals.filter(
                Q(title__icontains=search) | Q(description__icontains=search)
            )

        # Ordering ()
        if ordering == "Newest":
            journals = journals.order_by("-created_at")
        elif ordering == "Oldest":
            journals = journals.order_by("created_at")
        elif ordering == "Alphabetical":
            journals = journals.order_by(Lower("title"), "created_at")
        elif ordering == "Happy to Angry":
            journals = journals.order_by(F("mood__weight").desc(nulls_last=True), "-created_at")
        elif ordering == "Angry to Happy":
            journals = journals.order_by(F("mood__weight").asc(nulls_last=True), "-created_at")
        else:
            journals = journals.order_by("-created_at")

        journals = (
            journals
            .select_related("mood", "user")
            .prefetch_related("tags", "images", "documents", "audios")
            .annotate(
                is_bookmarked=Exists(
                    Bookmark.objects.filter(user=request.user, journal_id=OuterRef("pk"))
                )
            )
        )

        data = [format_journal(journal) for journal in journals]

        return Response(
            {"success": True, "message": "Journal list fetched successfully", "data": data},
            status=status.HTTP_200_OK
        )

    def post(self, request):
        ser = JournalSerializer(data=request.data, context={"request": request})
        if ser.is_valid():
            try:
                journal = ser.save()
                return Response(
                    {
                        "code": status.HTTP_201_CREATED,
                        "success": True,
                        "message": "Journal created successfully",
                        "data": {"id": journal.id, "title": journal.title},
                    },
                    status=status.HTTP_201_CREATED,
                )
            except serializers.ValidationError as ve:
                return Response(
                    {
                        "code": status.HTTP_400_BAD_REQUEST,
                        "success": False,
                        "message": "Validation error",
                        "errors": ve.detail,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )
            except Exception as e:
                return Response(
                    {
                        "code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                        "success": False,
                        "message": f"Error creating journal: {str(e)}",
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        return Response(
            {
                "code": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Validation error",
                "errors": ser.errors,
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    def put(self, request, pk):
        journal = get_object_or_404(Journal, pk=pk, user=request.user)
        ser = JournalSerializer(journal, data=request.data, partial=True, context={"request": request})
        if ser.is_valid():
            try:
                updated_journal = ser.save()
                return Response(
                    {
                        "success": True,
                        "message": "Journal updated successfully",
                        "journal_id": updated_journal.id,
                    },
                    status=status.HTTP_200_OK,
                )
            except Exception as e:
                return Response(
                    {"success": False, "message": f"Error updating journal: {str(e)}"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )

        return Response(
            {"success": False, "message": "Validation error", "errors": ser.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    def delete(self, request, pk=None):
        
        # Single delete (existing behavior)
        if pk is not None:
            journal = get_object_or_404(Journal, pk=pk, user=request.user)
            journal.delete()
            return Response(
                {"success": True, "message": "Journal deleted successfully", },
                status=status.HTTP_200_OK,
            )

        # Bulk delete
        ids = request.data.get("ids")
        if not isinstance(ids, list) or not ids:
            return Response(
                {
                    "success": False,
                    "message": "Journal deleted successfully",
                    "errors": {"ids": ["This field is required and must be a non-empty list of IDs."]},
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Ensure all are ints (or castable)
        try:
            ids = [int(x) for x in ids]
        except (TypeError, ValueError):
            return Response(
                {
                    "success": False,
                    "message": "'ids' must contain integers only.",
                    "errors": {"ids": ["Invalid ID in list"]},
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        qs = Journal.objects.filter(user=request.user, id__in=ids)
        existing_ids = list(qs.values_list("id", flat=True))
        not_found = [i for i in ids if i not in existing_ids]

        deleted_count, _ = qs.delete()

        return Response(
            {
                "success": True,
                "message": f"{deleted_count} journal(s) deleted successfully",
                # "deleted_ids": existing_ids,
                # "not_found_ids": not_found,
            },
            status=status.HTTP_200_OK,
        )


class JournalBookmarkView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        journals = (
            Journal.objects
            .filter(bookmarks__user=request.user)
            .select_related("mood", "user")
            .prefetch_related("tags", "images", "documents", "audios")
            .annotate(
                is_bookmarked=Exists(
                    Bookmark.objects.filter(user=request.user, journal_id=OuterRef("pk"))
                )
            )
            .order_by("-created_at")
        )
        data = [format_journal(j) for j in journals]
        return Response(
            {"success": True, "message": "Bookmark list fetched successfully", "data": data},
            status=status.HTTP_200_OK
        )

    def post(self, request, pk):
        journal = get_object_or_404(Journal, pk=pk)
        if Bookmark.objects.filter(user=request.user, journal=journal).exists():
            Bookmark.objects.filter(user=request.user, journal=journal).delete()
            response = {
                "success": True,
                "message": "Bookmark removed successfully",
                "is_bookmark": False,
            }
            return Response(response, status=status.HTTP_200_OK)
        else:
            Bookmark.objects.create(user=request.user, journal=journal)
            response = {
                "success": True,
                "message": "Bookmark added successfully",
                "is_bookmark": True,
            }
            return Response(response, status=status.HTTP_200_OK)


class JournalImageUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        journal = Journal.objects.filter(pk=pk, user=request.user).first()
        if not journal:
            response = {"success": False, "message": "Journal not found", "data": None}
            return Response(response, status=status.HTTP_404_NOT_FOUND)

        files = request.FILES.getlist("images")
        created_objs = [
            JournalImageSerializer(
                JournalImage.objects.create(journal=journal, image=f)
            ).data
            for f in files
        ]
        response = {
            "success": True,
            "message": "Images uploaded successfully",
            "data": created_objs,
        }
        return Response(response, status=status.HTTP_201_CREATED)


class JournalDocumentUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        journal = Journal.objects.filter(pk=pk, user=request.user).first()
        if not journal:
            response = {"success": False, "message": "Journal not found", "data": None}
            return Response(response, status=status.HTTP_404_NOT_FOUND)

        files = request.FILES.getlist("documents")
        created_objs = [
            JournalDocumentSerializer(
                JournalDocument.objects.create(journal=journal, document=f)
            ).data
            for f in files
        ]
        response = {
            "success": True,
            "message": "Documents uploaded successfully",
            "data": created_objs,
        }
        return Response(response, status=status.HTTP_201_CREATED)


class JournalVoiceUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, pk):
        journal = Journal.objects.filter(pk=pk, user=request.user).first()
        if not journal:
            return Response(
                {"success": False, "message": "Journal not found", "data": None},
                status=status.HTTP_404_NOT_FOUND
            )

        files = request.FILES.getlist("voices") or request.FILES.getlist("audios")
        if not files:
            return Response(
                {"success": False, "message": "No voice files provided", "data": None},
                status=status.HTTP_400_BAD_REQUEST
            )

        created = []
        for f in files:
            # size limit
            size = getattr(f, "size", None)
            if size is not None and size > MAX_AUDIO_SIZE:
                return Response(
                    {"success": False, "message": "Voice file must be ≤ 100MB", "data": None},
                    status=status.HTTP_400_BAD_REQUEST
                )
            # content-type
            ctype = getattr(f, "content_type", None)
            if ctype and ctype not in ALLOWED_AUDIO_CT:
                return Response(
                    {"success": False, "message": "Only mp3/m4a/wav/ogg/webm allowed", "data": None},
                    status=status.HTTP_400_BAD_REQUEST
                )

            obj = JournalAudio.objects.create(journal=journal, audio=f)
            created.append({"id": obj.id, "url": obj.audio.url})

        return Response(
            {"success": True, "message": "Voices uploaded successfully", "data": created},
            status=status.HTTP_201_CREATED
        )


class ModeListView(APIView):
    def get(self, request):
        modes = Mood.objects.all()
        serializer = ModeSerializer(modes, many=True)
        response = {
            "success": True,
            "message": "Mood list fetched successfully",
            "data": serializer.data,
        }
        return Response(response, status=status.HTTP_200_OK)


class TagListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        tags = Tags.objects.filter(user=request.user).order_by("name")
        serializer = TagsSerializer(tags, many=True, context={'request': request})
        return Response({
            "success": True,
            "message": "Tag list fetched successfully",
            "data": serializer.data,
        }, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = TagsSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            tag = serializer.save(user=request.user)
            return Response({
                "success": True,
                "message": "Tag created successfully",
                "data": TagsSerializer(tag, context={'request': request}).data,
            }, status=status.HTTP_201_CREATED)

        return Response({
            "success": False,
            "message": "Validation error",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class TagDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, user):
        return get_object_or_404(Tags, pk=pk, user=user)

    def get(self, request, pk):
        tag = self.get_object(pk, request.user)
        serializer = TagsSerializer(tag, context={'request': request})
        return Response({
            "success": True,
            "message": "Tag detail fetched successfully",
            "data": serializer.data,
        }, status=status.HTTP_200_OK)

    def put(self, request, pk):
        tag = self.get_object(pk, request.user)
        serializer = TagsSerializer(tag, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({
                "success": True,
                "message": "Tag updated successfully",
                "data": serializer.data
            }, status=status.HTTP_200_OK)

        return Response({
            "success": False,
            "message": "Validation error",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        tag = self.get_object(pk, request.user)
        tag.delete()
        return Response({
            "success": True,
            "message": "Tag deleted successfully"
        }, status=status.HTTP_200_OK)


class DailyQuoteAPIView(APIView):
    def get(self, request):
        quotes = DailyQuote.objects.all()
        if not quotes.exists():
            return Response({
                "status": status.HTTP_404_NOT_FOUND,
                "success": False,
                "message": "No quotes available"
            }, status=status.HTTP_404_NOT_FOUND)

        date_str = request.query_params.get('day')
        try:
            selected_date = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else date.today()
        except ValueError:
            return Response({
                "status": status.HTTP_400_BAD_REQUEST,
                "success": False,
                "message": "Invalid date"
            }, status=status.HTTP_400_BAD_REQUEST)

        quote_index = int(sha256(str(selected_date).encode()).hexdigest(), 16) % quotes.count()
        quote = quotes[quote_index]

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Quote of the day retrieved successfully",
            "data": {
                "date": str(selected_date),
                "quote": quote.text
            }}, status=status.HTTP_200_OK)


class QuickSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # --- Find today's latest mood (if any) ---
        today = now().date()
        today_entry = (
            Journal.objects
            .filter(user=user, created_at__date=today, mood__isnull=False)
            .select_related("mood")
            .order_by("-created_at")
            .first()
        )
        today_mood = None
        if today_entry and today_entry.mood:
            m = today_entry.mood
            today_mood = {
                "name": m.name,
                "icon": request.build_absolute_uri(m.icon.url) if getattr(m, "icon", None) else None,
            }

        # --- Recent Journals: last 4 entries from last 7 days ---
        seven_days_ago = now() - timedelta(days=7)
        recent_journal = []
        latest_journals = (
            Journal.objects
            .filter(user=user, created_at__gte=seven_days_ago)
            .order_by("-created_at")
            .select_related("mood")
            .annotate(  # << add is_bookmarked
                is_bookmarked=Exists(
                    Bookmark.objects.filter(user=user, journal_id=OuterRef("pk"))
                )
            )[:4]
        )
        for j in latest_journals:
            recent_journal.append({
                "id": j.id,
                "title": j.title,
                "description": j.description,
                "created_at": j.created_at,
                "mood": {
                    "id": j.mood.id,
                    "name": j.mood.name,
                    "icon": j.mood.icon.url if (j.mood and j.mood.icon) else None
                } if j.mood else None,
                "tags": list(j.tags.values("id", "name")),
                "is_bookmarked": bool(getattr(j, "is_bookmarked", False)), 
            })

        # --- All-time stats for achievements ---
        all_journals = Journal.objects.filter(user=user).order_by("created_at")
        created_dates = set(all_journals.values_list("created_at__date", flat=True))
        streak_days = self.calculate_streak(created_dates)
        total_entries = all_journals.count()

        AchievementAPIView().calculate_achievements(
            request=request,
            journals=all_journals,
            total_entries=total_entries,
            streak=streak_days
        )

        quick_summary = []
        for ach_type in ["entry", "streak", "emotion"]:
            latest_ua = (
                UserAchievement.objects
                .filter(user=user, achievement__type=ach_type)
                .select_related("achievement")
                .order_by("-unlocked_at")
                .first()
            )
            if latest_ua:
                ach = latest_ua.achievement
                quick_summary.append({
                    "type": ach.type,
                    "title": ach.name,
                    "icon": request.build_absolute_uri(ach.icon.url) if ach.icon else None,
                    "description": ach.description
                })

        if today_mood:
            quick_summary.append({
                "type": "today_mood",
                "title": today_mood["name"],
                "icon": today_mood["icon"],
                "description": f"You’re feeling {today_mood['name']} today."
            })

        return Response({
            "status": status.HTTP_200_OK,
            "success": True,
            "message": "Quick summary and recent journal retrieved successfully",
            "data": {
                "quick_summary": quick_summary,
                "recent_journal": recent_journal
            }
        })

    @staticmethod
    def calculate_streak(dates):
        if not dates:
            return 0
        dates = set(dates)
        cur = now().date()
        streak = 0
        while cur in dates:
            streak += 1
            cur -= timedelta(days=1)
        return streak
