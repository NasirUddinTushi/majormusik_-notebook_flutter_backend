from django.db import models
from django.conf import settings


class Mood(models.Model):
    name = models.CharField(max_length=100, unique=True)
    icon = models.ImageField(upload_to="mode_icons/", blank=True, null=True)
    is_positive = models.BooleanField(default=False)
    weight = models.IntegerField(default=0)

    def __str__(self):
        return self.name


class Tags(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tags'
    )
    name = models.CharField(max_length=100)

    class Meta:
        unique_together = ('user', 'name')
        ordering = ['name']

    def save(self, *args, **kwargs):
        self.name = self.name.lower().strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Journal(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    mood = models.ForeignKey(Mood, on_delete=models.SET_NULL, null=True)
    tags = models.ManyToManyField(Tags, blank=True, related_name='journals')
    description = models.TextField(null=True, blank=True)
    status = models.TextField(blank=True, null=True)
    reviewed_at = models.DateTimeField(null=True, blank=True, help_text="Timestamp when the entry was reviewed")

    def __str__(self):
        return self.title


class Bookmark(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    journal = models.ForeignKey(Journal, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Bookmark for {self.journal.title} by {self.user.username}"

class JournalImage(models.Model):
    journal = models.ForeignKey(Journal, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to="journal_images/", blank=True, null=True)


class JournalDocument(models.Model):
    journal = models.ForeignKey(Journal, on_delete=models.CASCADE, related_name='documents')
    document = models.FileField(upload_to="journal_documents/", null=True, blank=True)


class DailyQuote(models.Model):
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.text[:60] + "..."


class JournalAudio(models.Model):
    journal = models.ForeignKey(
        Journal, on_delete=models.CASCADE, related_name='audios'
    )
    # m4a/mp3/wav etc.
    audio = models.FileField(upload_to="journal_audios/", null=True, blank=True)

    def __str__(self):
        return f"Audio for {self.journal_id}"
