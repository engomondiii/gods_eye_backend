from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.reports.views import ReportViewSet, ScheduledReportViewSet

app_name = 'reports'

router = DefaultRouter()
router.register(r'', ReportViewSet, basename='report')
router.register(r'scheduled', ScheduledReportViewSet, basename='scheduled-report')

urlpatterns = [
    path('', include(router.urls)),
]