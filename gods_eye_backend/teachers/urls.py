from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.teachers.views import TeacherViewSet, ClassAssignmentViewSet

app_name = 'teachers'

router = DefaultRouter()
router.register(r'', TeacherViewSet, basename='teacher')
router.register(r'class-assignments', ClassAssignmentViewSet, basename='class-assignment')

urlpatterns = [
    path('', include(router.urls)),
]