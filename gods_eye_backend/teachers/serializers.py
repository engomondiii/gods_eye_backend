from rest_framework import serializers
from gods_eye_backend.teachers.models import Teacher, ClassAssignment
from gods_eye_backend.authentication.serializers import UserSerializer


class ClassAssignmentSerializer(serializers.ModelSerializer):
    """Class Assignment serializer"""
    grade_display = serializers.CharField(source='get_grade_display', read_only=True)
    term_display = serializers.CharField(source='get_term_display', read_only=True)
    
    class Meta:
        model = ClassAssignment
        fields = [
            'id', 'teacher', 'grade', 'grade_display', 'stream', 
            'subject', 'academic_year', 'term', 'term_display',
            'is_class_teacher', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TeacherSerializer(serializers.ModelSerializer):
    """Basic Teacher serializer"""
    user_data = UserSerializer(source='user', read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)
    full_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = Teacher
        fields = [
            'id', 'user', 'user_data', 'school', 'school_name',
            'employee_number', 'subject_specialization', 'full_name',
            'is_active', 'hired_date', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TeacherDetailSerializer(serializers.ModelSerializer):
    """Detailed Teacher serializer with class assignments"""
    user_data = UserSerializer(source='user', read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)
    class_assignments = ClassAssignmentSerializer(many=True, read_only=True)
    full_name = serializers.CharField(read_only=True)
    total_classes = serializers.SerializerMethodField()
    
    class Meta:
        model = Teacher
        fields = [
            'id', 'user', 'user_data', 'school', 'school_name',
            'employee_number', 'subject_specialization', 'full_name',
            'is_active', 'hired_date', 'class_assignments', 'total_classes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_total_classes(self, obj):
        """Get total number of class assignments"""
        return obj.class_assignments.count()


class TeacherCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a teacher"""
    
    class Meta:
        model = Teacher
        fields = [
            'user', 'school', 'employee_number', 
            'subject_specialization', 'hired_date'
        ]
    
    def validate(self, attrs):
        """Validate teacher creation"""
        user = attrs.get('user')
        school = attrs.get('school')
        
        # Check if user is a teacher
        if not user.is_teacher:
            raise serializers.ValidationError({
                'user': 'Selected user must have teacher role'
            })
        
        # Check if user already has a teacher profile
        if hasattr(user, 'teacher_profile'):
            raise serializers.ValidationError({
                'user': 'This user already has a teacher profile'
            })
        
        # Update user's school
        user.school = school
        user.save()
        
        return attrs


class TeacherStatisticsSerializer(serializers.Serializer):
    """Serializer for teacher statistics"""
    total_teachers = serializers.IntegerField()
    active_teachers = serializers.IntegerField()
    inactive_teachers = serializers.IntegerField()
    teachers_by_subject = serializers.DictField()
    total_class_assignments = serializers.IntegerField()