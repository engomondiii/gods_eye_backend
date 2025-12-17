from rest_framework import serializers
from gods_eye_backend.students.models import Student, GuardianStudentLink
from gods_eye_backend.core.utils import calculate_age


class GuardianStudentLinkSerializer(serializers.ModelSerializer):
    """Serializer for Guardian-Student Link"""
    guardian_name = serializers.CharField(source='guardian.user.get_full_name', read_only=True)
    guardian_phone = serializers.CharField(source='guardian.user.phone', read_only=True)
    guardian_email = serializers.CharField(source='guardian.user.email', read_only=True)
    guardian_id = serializers.IntegerField(source='guardian.id', read_only=True)
    relationship_display = serializers.CharField(source='get_relationship_display', read_only=True)
    
    class Meta:
        model = GuardianStudentLink
        fields = [
            'id', 'guardian', 'guardian_id', 'guardian_name', 
            'guardian_phone', 'guardian_email', 'student', 
            'relationship', 'relationship_display', 'is_primary',
            'can_receive_sms', 'can_receive_email', 
            'can_approve_payments', 'can_pick_up_student',
            'linked_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'linked_at', 'created_at', 'updated_at']


class StudentSerializer(serializers.ModelSerializer):
    """Basic Student serializer for listing"""
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)
    county_name = serializers.CharField(source='county.name', read_only=True)
    grade_display = serializers.CharField(source='get_current_grade_display', read_only=True)
    education_level_display = serializers.CharField(source='get_education_level_display', read_only=True)
    term_display = serializers.CharField(source='get_current_term_display', read_only=True)
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    grade_and_stream = serializers.CharField(read_only=True)
    
    class Meta:
        model = Student
        fields = [
            'id', 'first_name', 'middle_name', 'last_name', 'full_name',
            'date_of_birth', 'age', 'gender', 'gender_display',
            'admission_number', 'upi_number', 'school', 'school_name',
            'county', 'county_name', 'education_level', 'education_level_display',
            'current_grade', 'grade_display', 'stream', 'grade_and_stream',
            'current_term', 'term_display', 'house_name', 'photo', 'is_active',
            'created_at'
        ]
        read_only_fields = ['id', 'age', 'full_name', 'created_at']


class StudentDetailSerializer(serializers.ModelSerializer):
    """Detailed Student serializer with all information including guardians"""
    full_name = serializers.CharField(read_only=True)
    age = serializers.IntegerField(read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)
    school_data = serializers.SerializerMethodField()
    county_name = serializers.CharField(source='county.name', read_only=True)
    county_data = serializers.SerializerMethodField()
    grade_display = serializers.CharField(source='get_current_grade_display', read_only=True)
    education_level_display = serializers.CharField(source='get_education_level_display', read_only=True)
    term_display = serializers.CharField(source='get_current_term_display', read_only=True)
    gender_display = serializers.CharField(source='get_gender_display', read_only=True)
    grade_and_stream = serializers.CharField(read_only=True)
    guardians = GuardianStudentLinkSerializer(source='guardian_links', many=True, read_only=True)
    guardian_count = serializers.SerializerMethodField()
    primary_guardian = serializers.SerializerMethodField()
    
    class Meta:
        model = Student
        fields = [
            'id', 'first_name', 'middle_name', 'last_name', 'full_name',
            'date_of_birth', 'age', 'gender', 'gender_display', 
            'birth_certificate_number', 'school', 'school_name', 'school_data',
            'county', 'county_name', 'county_data', 'education_level', 
            'education_level_display', 'current_grade', 'grade_display', 
            'stream', 'grade_and_stream', 'admission_number', 'upi_number',
            'year_of_admission', 'current_term', 'term_display',
            'house_name', 'house_color', 'has_special_needs', 
            'special_needs_description', 'fingerprint_id', 'qr_code', 
            'photo', 'is_active', 'guardians', 'guardian_count', 
            'primary_guardian', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'age', 'full_name', 'created_at', 'updated_at']
    
    def get_school_data(self, obj):
        """Return school data"""
        if obj.school:
            return {
                'id': obj.school.id,
                'name': obj.school.name,
                'nemis_code': obj.school.nemis_code,
                'county': obj.school.county.name if obj.school.county else None,
            }
        return None
    
    def get_county_data(self, obj):
        """Return county data"""
        if obj.county:
            return {
                'id': obj.county.id,
                'name': obj.county.name,
                'code': obj.county.code,
            }
        return None
    
    def get_guardian_count(self, obj):
        """Get total number of guardians"""
        return obj.guardian_links.count()
    
    def get_primary_guardian(self, obj):
        """Get primary guardian details"""
        primary_link = obj.guardian_links.filter(is_primary=True).first()
        if primary_link:
            return {
                'id': primary_link.guardian.id,
                'name': primary_link.guardian.user.get_full_name(),
                'phone': primary_link.guardian.user.phone,
                'email': primary_link.guardian.user.email,
                'relationship': primary_link.get_relationship_display()
            }
        return None


class StudentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a student"""
    
    class Meta:
        model = Student
        fields = [
            'first_name', 'middle_name', 'last_name', 'date_of_birth',
            'gender', 'birth_certificate_number', 'school', 'county',
            'education_level', 'current_grade', 'stream', 'admission_number',
            'upi_number', 'year_of_admission', 'current_term',
            'house_name', 'house_color', 'has_special_needs', 
            'special_needs_description', 'photo'
        ]
    
    def validate_date_of_birth(self, value):
        """Validate age is between 3 and 25"""
        age = calculate_age(value)
        if age < 3:
            raise serializers.ValidationError('Student must be at least 3 years old')
        if age > 25:
            raise serializers.ValidationError('Student age cannot exceed 25 years')
        return value
    
    def validate_admission_number(self, value):
        """Validate admission number is unique within school"""
        school = self.initial_data.get('school')
        if Student.objects.filter(school=school, admission_number=value).exists():
            raise serializers.ValidationError(
                'A student with this admission number already exists in this school'
            )
        return value
    
    def validate_upi_number(self, value):
        """Validate UPI is unique globally"""
        if Student.objects.filter(upi_number=value).exists():
            raise serializers.ValidationError('A student with this UPI number already exists')
        return value
    
    def validate_birth_certificate_number(self, value):
        """Validate birth certificate format"""
        if not value.isdigit():
            raise serializers.ValidationError('Birth certificate number must contain only digits')
        if len(value) < 6 or len(value) > 10:
            raise serializers.ValidationError('Birth certificate number must be between 6 and 10 digits')
        return value


class StudentUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating a student"""
    
    class Meta:
        model = Student
        fields = [
            'first_name', 'middle_name', 'last_name', 'date_of_birth',
            'gender', 'current_grade', 'stream', 'current_term',
            'house_name', 'house_color', 'has_special_needs', 
            'special_needs_description', 'photo', 'is_active'
        ]
    
    def validate_date_of_birth(self, value):
        """Validate age is between 3 and 25"""
        age = calculate_age(value)
        if age < 3:
            raise serializers.ValidationError('Student must be at least 3 years old')
        if age > 25:
            raise serializers.ValidationError('Student age cannot exceed 25 years')
        return value


class StudentStatisticsSerializer(serializers.Serializer):
    """Serializer for student statistics"""
    total_students = serializers.IntegerField()
    active_students = serializers.IntegerField()
    inactive_students = serializers.IntegerField()
    students_by_grade = serializers.DictField()
    students_by_gender = serializers.DictField()
    students_with_guardians = serializers.IntegerField()
    students_without_guardians = serializers.IntegerField()
    average_age = serializers.FloatField()


class StudentMinimalSerializer(serializers.ModelSerializer):
    """Minimal student serializer for dropdowns and selections"""
    full_name = serializers.CharField(read_only=True)
    grade_and_stream = serializers.CharField(read_only=True)
    
    class Meta:
        model = Student
        fields = ['id', 'full_name', 'admission_number', 'grade_and_stream', 'photo']
        read_only_fields = ['id', 'full_name', 'grade_and_stream']