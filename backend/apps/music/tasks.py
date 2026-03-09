import logging
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)
_generator = None  # Lazy-loaded model

@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def generate_music_task(self, job_id: str):
    """Async Celery task — runs on GPU worker."""
    global _generator
    from .models import GenerationJob, Track
    from ai.musicgen_wrapper import TibetanMusicGenerator
    from apps.storage.azure_client import upload_audio

    job = GenerationJob.objects.get(id=job_id)
    job.status = "processing"
    job.save(update_fields=["status"])

    try:
        if _generator is None:
            _generator = TibetanMusicGenerator()

        audio_path = _generator.generate(
            prompt=job.prompt,
            duration=job.duration,
            temperature=job.temperature,
        )

        blob_url = upload_audio(
            local_path=audio_path,
            blob_name=f"{job.user_id}/{job.id}.mp3",
        )

        track_count = Track.objects.filter(user=job.user).count() + 1
        Track.objects.create(
            user=job.user,
            job=job,
            title=f"Tibetan Sound #{track_count}",
            prompt=job.prompt,
            audio_url=blob_url,
            duration_seconds=job.duration,
        )

        job.status       = "completed"
        job.completed_at = timezone.now()
        job.save(update_fields=["status", "completed_at"])

        # Increment user generation counter
        job.user.__class__.objects.filter(pk=job.user_id).update(
            total_generations=job.user.total_generations + 1
        )

    except Exception as exc:
        logger.error("Generation failed for job %s: %s", job_id, exc)
        job.status        = "failed"
        job.error_message = str(exc)
        job.save(update_fields=["status", "error_message"])
        raise self.retry(exc=exc)
