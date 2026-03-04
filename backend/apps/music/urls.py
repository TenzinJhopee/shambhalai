from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GenerationViewSet, TrackViewSet

router = DefaultRouter()
router.register("generate", GenerationViewSet, basename="generation")
router.register("tracks",   TrackViewSet,      basename="track")

urlpatterns = [path("", include(router.urls))]
