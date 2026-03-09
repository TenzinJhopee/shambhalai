from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import GenerationJob, Track
from .serializers import GenerationJobSerializer, TrackSerializer
from .tasks import generate_music_task

class GenerationViewSet(viewsets.ModelViewSet):
    serializer_class   = GenerationJobSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names  = ["get", "post"]

    def get_queryset(self):
        return GenerationJob.objects.filter(user=self.request.user)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        job = serializer.save(user=request.user)
        generate_music_task.delay(str(job.id))
        return Response(serializer.data, status=status.HTTP_202_ACCEPTED)

    @action(detail=True, methods=["get"])
    def status(self, request, pk=None):
        job  = self.get_object()
        data = {"status": job.status, "job_id": str(job.id)}
        if job.status == "completed":
            data["track"] = TrackSerializer(job.track, context={"request": request}).data
        elif job.status == "failed":
            data["error"] = job.error_message
        return Response(data)


class TrackViewSet(viewsets.ModelViewSet):
    serializer_class = TrackSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        if self.request.query_params.get("mine") and self.request.user.is_authenticated:
            return Track.objects.filter(user=self.request.user)
        return Track.objects.filter(is_public=True)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def like(self, request, pk=None):
        track = self.get_object()
        if request.user in track.likes.all():
            track.likes.remove(request.user)
            return Response({"liked": False, "count": track.like_count})
        track.likes.add(request.user)
        return Response({"liked": True, "count": track.like_count})

    @action(detail=True, methods=["post"])
    def play(self, request, pk=None):
        Track.objects.filter(pk=pk).update(plays=Track.objects.get(pk=pk).plays + 1)
        return Response({"ok": True})
