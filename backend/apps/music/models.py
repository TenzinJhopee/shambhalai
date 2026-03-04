import uuid
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class GenerationJob(models.Model):
    STATUS_CHOICES = [
        ("pending",    "Pending"),
        ("processing", "Processing"),
        ("completed",  "Completed"),
        ("failed",     "Failed"),
    ]

    id            = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user          = models.ForeignKey(User, on_delete=models.CASCADE, related_name="jobs")
    prompt        = models.TextField()
    duration      = models.IntegerField(default=30)          # seconds
    temperature   = models.FloatField(default=1.0)
    status        = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    error_message = models.TextField(blank=True)
    created_at    = models.DateTimeField(auto_now_add=True)
    completed_at  = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]


class Track(models.Model):
    id               = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user             = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tracks")
    job              = models.OneToOneField(GenerationJob, on_delete=models.CASCADE)
    title            = models.CharField(max_length=200)
    prompt           = models.TextField()
    audio_url        = models.URLField()
    waveform_data    = models.JSONField(default=list)
    duration_seconds = models.FloatField(default=0)
    is_public        = models.BooleanField(default=False)
    plays            = models.PositiveIntegerField(default=0)
    likes            = models.ManyToManyField(User, related_name="liked_tracks", blank=True)
    created_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def like_count(self):
        return self.likes.count()
