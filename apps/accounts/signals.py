from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from apps.journal.models import Tags  # Replace 'yourapp' with your app name


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_default_tags(sender, instance, created, **kwargs):
    if created:  # Only run when user is created, not updated
        default_tags = ['Work', 'Exercise' 'Relationship', 'Education', 'Family', 'Finance']
        for tag_name in default_tags:
            Tags.objects.create(user=instance, name=tag_name)
