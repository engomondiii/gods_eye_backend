from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView
from django.contrib.auth import login, logout
from gods_eye_backend.authentication.models import CustomUser
from gods_eye_backend.authentication.serializers import (
    UserSerializer,
    UserDetailSerializer,
    RegisterSerializer,
    LoginSerializer,
    ChangePasswordSerializer,
    PasswordResetRequestSerializer,
    PasswordResetConfirmSerializer,
    UserUpdateSerializer
)


class RegisterView(generics.CreateAPIView):
    """
    User Registration
    POST /api/auth/register/
    
    Body:
    {
        "username": "string",
        "email": "string",
        "password": "string",
        "password2": "string",
        "first_name": "string",
        "middle_name": "string" (optional),
        "last_name": "string",
        "phone": "+254XXXXXXXXX" (optional),
        "is_teacher": true/false,
        "is_guardian": true/false,
        "is_school_admin": true/false,
        "school": 1 (required for school_admin and teacher)
    }
    """
    queryset = CustomUser.objects.all()
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        # Serialize user data
        user_serializer = UserDetailSerializer(user)
        
        return Response({
            'user': user_serializer.data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'message': 'User registered successfully'
        }, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """
    User Login
    POST /api/auth/login/
    
    Body:
    {
        "username": "string",
        "password": "string"
    }
    
    Response includes:
    - user: Full user data including school_data
    - access: JWT access token
    - refresh: JWT refresh token
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        
        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)
        
        # Update last login
        login(request, user)
        
        # Serialize user data (includes school_data if applicable)
        user_serializer = UserDetailSerializer(user)
        
        return Response({
            'user': user_serializer.data,
            'access': str(refresh.access_token),
            'refresh': str(refresh),
            'message': 'Login successful'
        }, status=status.HTTP_200_OK)


class LogoutView(APIView):
    """
    User Logout
    POST /api/auth/logout/
    
    Body:
    {
        "refresh": "refresh_token_here"
    }
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            logout(request)
            
            return Response({
                'message': 'Logout successful'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({
                'error': 'Invalid token or token already blacklisted'
            }, status=status.HTTP_400_BAD_REQUEST)


class ChangePasswordView(APIView):
    """
    Change Password
    POST /api/auth/change-password/
    
    Body:
    {
        "old_password": "string",
        "new_password": "string",
        "new_password2": "string"
    }
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ChangePasswordSerializer(
            data=request.data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({
            'message': 'Password changed successfully'
        }, status=status.HTTP_200_OK)


class PasswordResetRequestView(APIView):
    """
    Request Password Reset
    POST /api/auth/reset-password/
    
    Body:
    {
        "email": "user@example.com"
    }
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        
        # TODO: Send password reset email with token
        # For now, just return success message
        
        return Response({
            'message': 'Password reset email sent. Please check your inbox.'
        }, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    """
    Confirm Password Reset
    POST /api/auth/reset-password/confirm/
    
    Body:
    {
        "token": "reset_token",
        "new_password": "string",
        "new_password2": "string"
    }
    """
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # TODO: Validate token and reset password
        # For now, just return success message
        
        return Response({
            'message': 'Password has been reset successfully'
        }, status=status.HTTP_200_OK)


class CurrentUserView(APIView):
    """
    Get Current User
    GET /api/auth/me/
    
    Returns full user data including school_data
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UpdateProfileView(APIView):
    """
    Update User Profile
    PATCH /api/auth/profile/
    
    Body:
    {
        "first_name": "string",
        "middle_name": "string",
        "last_name": "string",
        "phone": "+254XXXXXXXXX",
        "email": "user@example.com",
        "bio": "string"
    }
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def patch(self, request):
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        # Return updated user data
        user_serializer = UserDetailSerializer(request.user)
        return Response({
            'message': 'Profile updated successfully',
            'user': user_serializer.data
        }, status=status.HTTP_200_OK)