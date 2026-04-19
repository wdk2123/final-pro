from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import SyncPushView, SyncPullView, SyncBatchViewSet

router = DefaultRouter()
router.register(r"sync/batches", SyncBatchViewSet, basename="sync-batch")

urlpatterns = [
    path("sync/push/", SyncPushView.as_view(), name="sync-push"),
    path("sync/pull/", SyncPullView.as_view(), name="sync-pull"),
] + router.urls