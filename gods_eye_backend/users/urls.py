from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.users.views import UserManagementViewSet

app_name = 'users'

router = DefaultRouter()
router.register(r'', UserManagementViewSet, basename='user')

urlpatterns = [
    path('', include(router.urls)),
]