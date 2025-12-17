from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.biometrics.views import BiometricRecordViewSet, BiometricScanLogViewSet

app_name = 'biometrics'

router = DefaultRouter()
router.register(r'', BiometricRecordViewSet, basename='biometric')
router.register(r'scan-logs', BiometricScanLogViewSet, basename='biometric-scan-log')

urlpatterns = [
    path('', include(router.urls)),
]