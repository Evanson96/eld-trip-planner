from rest_framework.routers import DefaultRouter
from .views import TripViewSet, LogEntryViewSet

router = DefaultRouter()
router.register(r"trips", TripViewSet, basename="trips")
router.register(r"logs", LogEntryViewSet, basename="logs")

urlpatterns = router.urls
