from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.guardians.views import GuardianViewSet, GuardianLinkRequestViewSet

app_name = 'guardians'

router = DefaultRouter()
router.register(r'', GuardianViewSet, basename='guardian')
router.register(r'link-requests', GuardianLinkRequestViewSet, basename='guardian-link-request')

urlpatterns = [
    path('', include(router.urls)),
]