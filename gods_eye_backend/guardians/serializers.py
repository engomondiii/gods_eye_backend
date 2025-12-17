from rest_framework import serializers
from django.utils import timezone
from gods_eye_backend.guardians.models import Guardian, GuardianLinkRequest, GuardianApproval
from gods_eye_backend.authentication.serializers import UserSerializer
from gods_eye_backend.students.serializers import StudentSerializer


class GuardianApprovalSerializer(serializers.ModelSerializer):
    """Guardian Approval serializer"""
    guardian_name = serializers.CharField(source='guardian.full_name', read_only=True)
    
    class Meta:
        model = GuardianApproval
        fields = [
            'id', 'link_request', 'guardian', 'guardian_name',
            'approved', 'approved_at', 'notes', 'created_at'
        ]
        read_only_fields = ['id', 'approved_at', 'created_at']


class GuardianLinkRequestSerializer(serializers.ModelSerializer):
    """Guardian Link Request serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    guardian_name = serializers.CharField(source='guardian.full_name', read_only=True)
    relationship_display = serializers.CharField(source='get_relationship_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    hours_until_expiry = serializers.FloatField(read_only=True)
    approval_progress = serializers.SerializerMethodField()
    
    class Meta:
        model = GuardianLinkRequest
        fields = [
            'id', 'student', 'student_name', 'guardian', 'guardian_name',
            'relationship', 'relationship_display', 'status', 'status_display',
            'requires_teacher_approval', 'teacher_approved', 'teacher_approved_by',
            'teacher_approved_at', 'expires_at', 'is_expired', 'hours_until_expiry',
            'notes', 'rejection_reason', 'approval_progress', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'status', 'teacher_approved', 'teacher_approved_by',
            'teacher_approved_at', 'expires_at', 'created_at', 'updated_at'
        ]
    
    def get_approval_progress(self, obj):
        """Get approval progress"""
        return obj.get_approval_progress()


class GuardianLinkRequestDetailSerializer(serializers.ModelSerializer):
    """Detailed Guardian Link Request serializer with approvals"""
    student_data = StudentSerializer(source='student', read_only=True)
    guardian_name = serializers.CharField(source='guardian.full_name', read_only=True)
    relationship_display = serializers.CharField(source='get_relationship_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    approvals = GuardianApprovalSerializer(many=True, read_only=True)
    approval_progress = serializers.SerializerMethodField()
    is_expired = serializers.BooleanField(read_only=True)
    hours_until_expiry = serializers.FloatField(read_only=True)
    
    class Meta:
        model = GuardianLinkRequest
        fields = [
            'id', 'student', 'student_data', 'guardian', 'guardian_name',
            'relationship', 'relationship_display', 'status', 'status_display',
            'requires_teacher_approval', 'teacher_approved', 'teacher_approved_by',
            'teacher_approved_at', 'expires_at', 'is_expired', 'hours_until_expiry',
            'notes', 'rejection_reason', 'approvals', 'approval_progress',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'status', 'created_at', 'updated_at']
    
    def get_approval_progress(self, obj):
        """Get approval progress"""
        return obj.get_approval_progress()


class GuardianSerializer(serializers.ModelSerializer):
    """Basic Guardian serializer"""
    user_data = UserSerializer(source='user', read_only=True)
    full_name = serializers.CharField(read_only=True)
    student_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Guardian
        fields = [
            'id', 'user', 'user_data', 'full_name', 'alternate_phone',
            'address', 'emergency_contact_name', 'emergency_contact_phone',
            'emergency_contact_relationship', 'is_verified', 'verified_at',
            'student_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'is_verified', 'verified_at', 'created_at', 'updated_at']
    
    def get_student_count(self, obj):
        """Get total number of linked students"""
        return obj.student_links.count()


class GuardianDetailSerializer(serializers.ModelSerializer):
    """Detailed Guardian serializer with students"""
    user_data = UserSerializer(source='user', read_only=True)
    full_name = serializers.CharField(read_only=True)
    students = serializers.SerializerMethodField()
    student_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Guardian
        fields = [
            'id', 'user', 'user_data', 'full_name', 'alternate_phone',
            'address', 'emergency_contact_name', 'emergency_contact_phone',
            'emergency_contact_relationship', 'is_verified', 'verified_at',
            'verified_by', 'students', 'student_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'is_verified', 'verified_at', 'verified_by', 'created_at', 'updated_at']
    
    def get_students(self, obj):
        """Get linked students"""
        from gods_eye_backend.students.serializers import GuardianStudentLinkSerializer
        links = obj.student_links.select_related('student').all()
        return GuardianStudentLinkSerializer(links, many=True).data
    
    def get_student_count(self, obj):
        """Get total number of linked students"""
        return obj.student_links.count()


class GuardianCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a guardian"""
    
    class Meta:
        model = Guardian
        fields = [
            'user', 'alternate_phone', 'address',
            'emergency_contact_name', 'emergency_contact_phone',
            'emergency_contact_relationship'
        ]
    
    def validate(self, attrs):
        """Validate guardian creation"""
        user = attrs.get('user')
        
        # Check if user is a guardian
        if not user.is_guardian:
            raise serializers.ValidationError({
                'user': 'Selected user must have guardian role'
            })
        
        # Check if user already has a guardian profile
        if hasattr(user, 'guardian_profile'):
            raise serializers.ValidationError({
                'user': 'This user already has a guardian profile'
            })
        
        return attrs


class GuardianDashboardSerializer(serializers.Serializer):
    """Serializer for guardian dashboard data"""
    total_students = serializers.IntegerField()
    pending_link_requests = serializers.IntegerField()
    pending_approvals = serializers.IntegerField()
    recent_students = serializers.ListField()