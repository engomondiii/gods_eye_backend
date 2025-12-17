from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.otc.views import OneTimeCodeViewSet

app_name = 'otc'

router = DefaultRouter()
router.register(r'', OneTimeCodeViewSet, basename='otc')

urlpatterns = [
    path('', include(router.urls)),
]