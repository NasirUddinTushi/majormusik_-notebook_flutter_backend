from pathlib import Path
from rest_framework import serializers
from .models import Journal, JournalImage, JournalDocument, JournalAudio, Mood, Tags

# ---- Audio validation configs ----
MAX_AUDIO_SIZE = 100 * 1024 * 1024  # 100 MB
ALLOWED_AUDIO_CT = {
    "audio/mpeg", "audio/mp4", "audio/x-m4a",
    "audio/wav", "audio/x-wav", "audio/ogg",
    "audio/webm", "video/webm"   # some clients send webm as video/webm
}
ALLOWED_AUDIO_EXT = {".mp3", ".m4a", ".wav", ".ogg", ".webm"}

class TagsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tags
        fields = ['id', 'name']

    # keep the per-user uniqueness behavior
    def validate_name(self, value):
        value = value.strip().lower()
        request = self.context.get('request')
        user = getattr(request, "user", None)
        qs = Tags.objects.filter(name__iexact=value)
        if user is not None:
            qs = qs.filter(user=user)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A tag with this name already exists for this user.")
        return value

class ModeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mood
        fields = ['id', 'name']

class JournalImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = JournalImage
        fields = ['image']

class JournalDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = JournalDocument
        fields = ['document']

class JournalSerializer(serializers.ModelSerializer):
    mood = serializers.PrimaryKeyRelatedField(queryset=Mood.objects.all())
    tags = serializers.PrimaryKeyRelatedField(many=True, queryset=Tags.objects.all())

    # Preferred list fields
    images = serializers.ListField(child=serializers.ImageField(), write_only=True, required=False)
    documents = serializers.ListField(child=serializers.FileField(), write_only=True, required=False)
    audios = serializers.ListField(child=serializers.FileField(), write_only=True, required=False)

    # Aliases (single/alt keys; we'll merge them)
    image = serializers.ImageField(write_only=True, required=False)
    document = serializers.FileField(write_only=True, required=False)
    voices = serializers.ListField(child=serializers.FileField(), write_only=True, required=False)

    class Meta:
        model = Journal
        fields = [
            "id", "title", "description", "status", "mood", "tags",
            "images", "image", "documents", "document", "audios", "voices",
            "created_at"
        ]
        read_only_fields = ["created_at"]

    # ---- helpers ----
    def _validate_audio(self, f):
        size = getattr(f, "size", None)
        if size is not None and size > MAX_AUDIO_SIZE:
            raise serializers.ValidationError("Voice file must be ≤ 100MB.")

        ctype = getattr(f, "content_type", None)
        ext = Path(getattr(f, "name", "")).suffix.lower()
        if ctype:
            if (ctype not in ALLOWED_AUDIO_CT) and (ext not in ALLOWED_AUDIO_EXT):
                raise serializers.ValidationError("Only mp3/m4a/wav/ogg/webm allowed.")
        else:
            if ext and ext not in ALLOWED_AUDIO_EXT:
                raise serializers.ValidationError("Only mp3/m4a/wav/ogg/webm allowed.")
        return f

    def _gather_many(self, base_list, *request_keys):
        """
        Merge serializer-validated list with raw request.FILES.getlist(...)
        so multiple files under a single key like 'image'/'document' are kept.
        """
        files = list(base_list or [])
        req = self.context.get("request")
        if req is not None:
            for key in request_keys:
                files.extend(req.FILES.getlist(key))
        return files

    # ---- create ----
    def create(self, validated_data):
        user = self.context["request"].user

        # start with serializer-validated lists
        images = list(validated_data.pop("images", []))
        documents = list(validated_data.pop("documents", []))
        audios = list(validated_data.pop("audios", []))

        # add alias single fields (if any)
        single_image = validated_data.pop("image", None)
        if single_image:
            images.append(single_image)
        single_doc = validated_data.pop("document", None)
        if single_doc:
            documents.append(single_doc)
        voices_alias = validated_data.pop("voices", [])
        if voices_alias:
            audios.extend(voices_alias)

        # also capture multiple files sent under the same single key
        images = self._gather_many(images, "image")
        documents = self._gather_many(documents, "document")
        audios = self._gather_many(audios, "voices", "audios")

        tags = validated_data.pop("tags", [])
        journal = Journal.objects.create(user=user, **validated_data)
        if tags:
            journal.tags.set(tags)

        for img in images:
            JournalImage.objects.create(journal=journal, image=img)
        for doc in documents:
            JournalDocument.objects.create(journal=journal, document=doc)
        for au in audios:
            self._validate_audio(au)
            JournalAudio.objects.create(journal=journal, audio=au)

        return journal


class JournalAudioSerializer(serializers.ModelSerializer):
    class Meta:
        model = JournalAudio
        fields = ["audio"]

    # keep validation consistent with JournalSerializer
    def validate_audio(self, f):
        size = getattr(f, "size", None)
        if size is not None and size > MAX_AUDIO_SIZE:
            raise serializers.ValidationError("Voice file must be ≤ 100MB.")

        ctype = getattr(f, "content_type", None)
        ext = Path(getattr(f, "name", "")).suffix.lower()
        if ctype:
            if (ctype not in ALLOWED_AUDIO_CT) and (ext not in ALLOWED_AUDIO_EXT):
                raise serializers.ValidationError("Only mp3/m4a/wav/ogg/webm allowed.")
        else:
            if ext and ext not in ALLOWED_AUDIO_EXT:
                raise serializers.ValidationError("Only mp3/m4a/wav/ogg/webm allowed.")
        return f
