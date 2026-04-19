from rest_framework.routers import DefaultRouter
from .views import CropViewSet, ReportViewSet

router = DefaultRouter()
router.register(r"crops", CropViewSet, basename="crop")
router.register(r"reports", ReportViewSet, basename="report")

urlpatterns = router.urls