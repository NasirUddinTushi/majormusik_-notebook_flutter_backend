from unfold.admin import ModelAdmin, TabularInline
from django.apps import apps


def register_admin():
    from project.admin_site import custom_admin_site

    Journal = apps.get_model("journal", "Journal")
    JournalImage = apps.get_model("journal", "JournalImage")
    JournalDocument = apps.get_model("journal", "JournalDocument")
    Mood = apps.get_model("journal", "Mood")
    Tags = apps.get_model("journal", "Tags")
    Bookmark = apps.get_model("journal", "Bookmark")
    DailyQuote = apps.get_model("journal", "DailyQuote")

    class JournalImageInline(TabularInline):
        model = JournalImage
        extra = 1

    class JournalDocumentInline(TabularInline):
        model = JournalDocument
        extra = 1

    class JournalAdmin(ModelAdmin):
        list_display = ('id', 'title', 'user', 'created_at', 'mood', 'status')
        list_filter = ('mood', 'tags', 'created_at')
        search_fields = ('title', 'description', 'status')
        inlines = [JournalImageInline, JournalDocumentInline]
        filter_horizontal = ('tags',)

    class MoodAdmin(ModelAdmin):
        list_display = ('name', 'is_positive')
        search_fields = ('name',)

    class TagsAdmin(ModelAdmin):
        list_display = ('name',)
        search_fields = ('name',)

    class JournalImageAdmin(ModelAdmin):
        list_display = ('journal', 'image')

    class JournalDocumentAdmin(ModelAdmin):
        list_display = ('journal', 'document')

    class BookmarkAdmin(ModelAdmin):
        list_display = ('user', 'journal', 'created_at')

    class DailyQuoteAdmin(ModelAdmin):
        list_display = ('short_text', 'created_at')
        ordering = ('-created_at',)

        def short_text(self, obj):
            return obj.text[:75] + "..." if len(obj.text) > 75 else obj.text

    custom_admin_site.register(Journal, JournalAdmin)
    custom_admin_site.register(Mood, MoodAdmin)
    custom_admin_site.register(Tags, TagsAdmin)
    custom_admin_site.register(JournalImage, JournalImageAdmin)
    custom_admin_site.register(JournalDocument, JournalDocumentAdmin)
    custom_admin_site.register(Bookmark, BookmarkAdmin)
    custom_admin_site.register(DailyQuote, DailyQuoteAdmin)
