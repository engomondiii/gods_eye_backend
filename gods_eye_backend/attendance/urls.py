from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.attendance.views import AttendanceRecordViewSet, AttendanceSummaryViewSet

app_name = 'attendance'

router = DefaultRouter()
router.register(r'', AttendanceRecordViewSet, basename='attendance')
router.register(r'summaries', AttendanceSummaryViewSet, basename='attendance-summary')

urlpatterns = [
    path('', include(router.urls)),
]