from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.students.views import StudentViewSet, GuardianStudentLinkViewSet

app_name = 'students'

router = DefaultRouter()
router.register(r'', StudentViewSet, basename='student')
router.register(r'guardian-links', GuardianStudentLinkViewSet, basename='guardian-student-link')

urlpatterns = [
    path('', include(router.urls)),
]