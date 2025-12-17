from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from gods_eye_backend.authentication.models import CustomUser


class UserSerializer(serializers.ModelSerializer):
    """Basic user serializer for listing"""
    role = serializers.CharField(source='get_role', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True, allow_null=True)
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'email', 'first_name', 'middle_name', 
            'last_name', 'phone', 'profile_photo', 'bio',
            'is_superadmin', 'is_school_admin', 'is_teacher', 'is_guardian',
            'school', 'school_name', 'role', 'role_display', 
            'is_active', 'date_joined', 'last_login'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'role', 'role_display']


class UserDetailSerializer(serializers.ModelSerializer):
    """Detailed user serializer including school data"""
    role = serializers.CharField(source='get_role', read_only=True)
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    school_data = serializers.SerializerMethodField()
    
    class Meta:
        model = CustomUser
        fields = [
            'id', 'username', 'email', 'first_name', 'middle_name', 
            'last_name', 'phone', 'profile_photo', 'bio',
            'is_superadmin', 'is_school_admin', 'is_teacher', 'is_guardian',
            'school', 'school_data', 'role', 'role_display', 
            'is_active', 'date_joined', 'last_login', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'date_joined', 'last_login', 'role', 'role_display', 'created_at', 'updated_at']
    
    def get_school_data(self, obj):
        """Return school data if user has a school"""
        if obj.school:
            return {
                'id': obj.school.id,
                'name': obj.school.name,
                'nemis_code': obj.school.nemis_code,
                'county': obj.school.county.name if obj.school.county else None,
                'approval_status': obj.school.approval_status,
                'is_active': obj.school.is_active,
            }
        return None


class RegisterSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(
        write_only=True, 
        required=True, 
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password2 = serializers.CharField(
        write_only=True, 
        required=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = CustomUser
        fields = [
            'username', 'email', 'password', 'password2',
            'first_name', 'middle_name', 'last_name', 'phone',
            'is_superadmin', 'is_school_admin', 'is_teacher', 'is_guardian',
            'school'
        ]
    
    def validate(self, attrs):
        """Validate passwords match and role consistency"""
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({
                "password": "Password fields didn't match."
            })
        
        # Validate role and school consistency
        is_superadmin = attrs.get('is_superadmin', False)
        is_guardian = attrs.get('is_guardian', False)
        school = attrs.get('school')
        
        if is_superadmin and school:
            raise serializers.ValidationError({
                "school": "Super Admin should not be assigned to a school."
            })
        
        if is_guardian and school:
            raise serializers.ValidationError({
                "school": "Guardian should not be directly assigned to a school."
            })
        
        # School Admin and Teacher should have a school
        is_school_admin = attrs.get('is_school_admin', False)
        is_teacher = attrs.get('is_teacher', False)
        
        if (is_school_admin or is_teacher) and not school:
            raise serializers.ValidationError({
                "school": "School Admin and Teacher must be assigned to a school."
            })
        
        return attrs
    
    def validate_email(self, value):
        """Validate email is unique"""
        if CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value
    
    def create(self, validated_data):
        """Create user with hashed password"""
        validated_data.pop('password2')
        password = validated_data.pop('password')
        
        user = CustomUser.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        
        return user


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    username = serializers.CharField(required=True)
    password = serializers.CharField(
        required=True, 
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate credentials"""
        username = attrs.get('username')
        password = attrs.get('password')
        
        if username and password:
            user = authenticate(
                request=self.context.get('request'),
                username=username,
                password=password
            )
            
            if not user:
                raise serializers.ValidationError(
                    'Unable to log in with provided credentials.',
                    code='authorization'
                )
            
            if not user.is_active:
                raise serializers.ValidationError(
                    'User account is disabled.',
                    code='authorization'
                )
        else:
            raise serializers.ValidationError(
                'Must include "username" and "password".',
                code='authorization'
            )
        
        attrs['user'] = user
        return attrs


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change"""
    old_password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate passwords match"""
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({
                "new_password": "Password fields didn't match."
            })
        return attrs
    
    def validate_old_password(self, value):
        """Validate old password is correct"""
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Old password is incorrect.")
        return value


class PasswordResetRequestSerializer(serializers.Serializer):
    """Serializer for password reset request"""
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        """Validate email exists"""
        if not CustomUser.objects.filter(email=value).exists():
            raise serializers.ValidationError("No user with this email address.")
        return value


class PasswordResetConfirmSerializer(serializers.Serializer):
    """Serializer for password reset confirmation"""
    token = serializers.CharField(required=True)
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    new_password2 = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, attrs):
        """Validate passwords match"""
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({
                "new_password": "Password fields didn't match."
            })
        return attrs


class UserUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""
    
    class Meta:
        model = CustomUser
        fields = [
            'first_name', 'middle_name', 'last_name', 
            'phone', 'email', 'profile_photo', 'bio'
        ]
    
    def validate_email(self, value):
        """Validate email is unique (excluding current user)"""
        user = self.context['request'].user
        if CustomUser.objects.filter(email=value).exclude(id=user.id).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value