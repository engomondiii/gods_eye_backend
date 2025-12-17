from rest_framework import serializers
from gods_eye_backend.authentication.models import CustomUser
from gods_eye_backend.authentication.serializers import UserDetailSerializer

class UserManagementSerializer(UserDetailSerializer):
    """Serializer for user management by Super Admin"""
    pass