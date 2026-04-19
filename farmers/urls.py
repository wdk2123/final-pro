from rest_framework.routers import DefaultRouter
from .views import FarmerViewSet, PlotViewSet

router = DefaultRouter()
router.register(r"farmers", FarmerViewSet, basename="farmer")
router.register(r"plots", PlotViewSet, basename="plot")

urlpatterns = router.urls