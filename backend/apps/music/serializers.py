from rest_framework import serializers
from .models import GenerationJob, Track

class GenerationJobSerializer(serializers.ModelSerializer):
    class Meta:
        model  = GenerationJob
        fields = ["id", "prompt", "duration", "temperature", "status", "error_message", "created_at"]
        read_only_fields = ["id", "status", "error_message", "created_at"]

class TrackSerializer(serializers.ModelSerializer):
    like_count = serializers.ReadOnlyField()
    is_liked   = serializers.SerializerMethodField()
    username   = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model  = Track
        fields = [
            "id", "title", "prompt", "audio_url", "waveform_data",
            "duration_seconds", "is_public", "plays", "like_count",
            "is_liked", "username", "created_at",
        ]
        read_only_fields = ["id", "audio_url", "waveform_data", "plays", "created_at"]

    def get_is_liked(self, obj):
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            return obj.likes.filter(pk=request.user.pk).exists()
        return False
