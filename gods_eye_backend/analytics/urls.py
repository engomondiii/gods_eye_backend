from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.analytics.views import (
    DailyAnalyticsViewSet,
    WeeklyAnalyticsViewSet,
    MonthlyAnalyticsViewSet,
    DashboardViewSet
)

app_name = 'analytics'

router = DefaultRouter()
router.register(r'daily', DailyAnalyticsViewSet, basename='daily-analytics')
router.register(r'weekly', WeeklyAnalyticsViewSet, basename='weekly-analytics')
router.register(r'monthly', MonthlyAnalyticsViewSet, basename='monthly-analytics')
router.register(r'dashboard', DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
]