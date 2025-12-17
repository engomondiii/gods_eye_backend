from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.qrcodes.views import QRCodeViewSet, QRCodeScanLogViewSet

app_name = 'qrcodes'

router = DefaultRouter()
router.register(r'', QRCodeViewSet, basename='qrcode')
router.register(r'scan-logs', QRCodeScanLogViewSet, basename='qrcode-scan-log')

urlpatterns = [
    path('', include(router.urls)),
]