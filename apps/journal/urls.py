from django.urls import path
from .views import (
    JournalListCreateView,
    JournalImageUploadView,
    JournalDocumentUploadView,
    ModeListView,
    TagListCreateView,
    TagDetailView,
    JournalBookmarkView,
    DailyQuoteAPIView,
    QuickSummaryAPIView,
    JournalVoiceUploadView,

)


urlpatterns = [
    path("journal/", JournalListCreateView.as_view(), name="journal-list-create"),
    path("journal/<int:pk>/", JournalListCreateView.as_view(), name="journal-detail"),
    path(
        "journal/<int:pk>/images/",
        JournalImageUploadView.as_view(),
        name="journal-image-upload",
    ),
    path(
        "journal/<int:pk>/documents/",
        JournalDocumentUploadView.as_view(),
        name="journal-document-upload",
    ),

    path("journal/<int:pk>/voices/", JournalVoiceUploadView.as_view(), name="journal-voice-upload"),
    # Moods
    path("journal/moods/", ModeListView.as_view(), name="mood-list"),
    # Tags (list & create same endpoint)
    path("journal/tags/", TagListCreateView.as_view(), name="tag-list-create"),
    path("journal/tags/<int:pk>/", TagDetailView.as_view(), name="tag-detail"),
    path("journal/bookmark/", JournalBookmarkView.as_view(), name="journal-bookmark"),
    path("journal/bookmark/<int:pk>/view/", JournalBookmarkView.as_view(), name="journal-bookmark"),
    path("journal/bookmark/<int:pk>/add/", JournalBookmarkView.as_view(), name="journal-bookmark"),
    path('daily-quote/', DailyQuoteAPIView.as_view(), name='daily-quote'),
    path('quick-summary/', QuickSummaryAPIView.as_view(), name='quick-summary'),
]
