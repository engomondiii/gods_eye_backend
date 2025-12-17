from rest_framework import serializers
from gods_eye_backend.payments.models import (
    FeeStructure,
    PaymentRequest,
    Payment,
    MPesaTransaction
)
from decimal import Decimal


class FeeStructureSerializer(serializers.ModelSerializer):
    """Fee Structure serializer"""
    school_name = serializers.CharField(source='school.name', read_only=True)
    
    class Meta:
        model = FeeStructure
        fields = [
            'id', 'school', 'school_name', 'name', 'amount',
            'is_recurring', 'frequency', 'description', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class PaymentRequestSerializer(serializers.ModelSerializer):
    """Payment Request serializer"""
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    student_admission = serializers.CharField(source='student.admission_number', read_only=True)
    guardian_name = serializers.CharField(source='guardian.user.get_full_name', read_only=True)
    guardian_phone = serializers.CharField(source='guardian.user.phone', read_only=True)
    school_name = serializers.CharField(source='school.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    flexibility_display = serializers.CharField(source='get_flexibility_display', read_only=True)
    balance = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    is_overdue = serializers.BooleanField(read_only=True)
    payment_percentage = serializers.FloatField(read_only=True)
    
    class Meta:
        model = PaymentRequest
        fields = [
            'id', 'student', 'student_name', 'student_admission',
            'guardian', 'guardian_name', 'guardian_phone',
            'school', 'school_name', 'title', 'description',
            'total_amount', 'amount_paid', 'balance', 'status',
            'status_display', 'flexibility', 'flexibility_display',
            'minimum_payment', 'due_date', 'is_overdue',
            'payment_percentage', 'created_by', 'academic_year',
            'term', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'amount_paid', 'status', 'created_at', 'updated_at']


class PaymentRequestCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating payment requests"""
    
    class Meta:
        model = PaymentRequest
        fields = [
            'student', 'guardian', 'school', 'title', 'description',
            'total_amount', 'flexibility', 'minimum_payment',
            'due_date', 'academic_year', 'term'
        ]
    
    def validate(self, data):
        """Validate payment request data"""
        # Ensure minimum payment is less than total
        if data.get('minimum_payment') and data.get('total_amount'):
            if data['minimum_payment'] >= data['total_amount']:
                raise serializers.ValidationError({
                    'minimum_payment': 'Minimum payment must be less than total amount'
                })
        
        # Validate guardian is linked to student
        student = data.get('student')
        guardian = data.get('guardian')
        
        if student and guardian:
            is_linked = student.guardian_links.filter(guardian=guardian).exists()
            if not is_linked:
                raise serializers.ValidationError({
                    'guardian': 'Guardian is not linked to this student'
                })
        
        return data


class PaymentSerializer(serializers.ModelSerializer):
    """Payment serializer"""
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    verified_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_request', 'amount', 'payment_method',
            'payment_method_display', 'transaction_id', 'mpesa_receipt',
            'phone_number', 'status', 'status_display', 'verified_by',
            'verified_by_name', 'verified_at', 'notes', 'created_at'
        ]
        read_only_fields = ['id', 'verified_by', 'verified_at', 'created_at']
    
    def get_verified_by_name(self, obj):
        if obj.verified_by:
            return obj.verified_by.get_full_name()
        return None


class MPesaInitiateSerializer(serializers.Serializer):
    """Serializer for initiating M-Pesa payment"""
    payment_request = serializers.IntegerField(required=True)
    phone_number = serializers.CharField(required=True, max_length=15)
    amount = serializers.DecimalField(required=True, max_digits=10, decimal_places=2)
    
    def validate_phone_number(self, value):
        """Validate Kenyan phone number format"""
        # Remove spaces and special characters
        phone = value.replace(' ', '').replace('+', '').replace('-', '')
        
        # Should start with 254 or 07/01
        if phone.startswith('254'):
            if len(phone) != 12:
                raise serializers.ValidationError('Invalid phone number format')
        elif phone.startswith('0'):
            if len(phone) != 10:
                raise serializers.ValidationError('Invalid phone number format')
            # Convert to 254 format
            phone = '254' + phone[1:]
        else:
            raise serializers.ValidationError('Phone number must start with 254 or 0')
        
        return phone
    
    def validate_amount(self, value):
        """Validate amount is positive"""
        if value <= 0:
            raise serializers.ValidationError('Amount must be greater than 0')
        return value


class MPesaTransactionSerializer(serializers.ModelSerializer):
    """M-Pesa Transaction serializer"""
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = MPesaTransaction
        fields = [
            'id', 'payment_request', 'merchant_request_id',
            'checkout_request_id', 'phone_number', 'amount',
            'account_reference', 'transaction_desc', 'response_code',
            'response_description', 'customer_message', 'mpesa_receipt',
            'transaction_date', 'result_code', 'result_desc',
            'status', 'status_display', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class PaymentStatisticsSerializer(serializers.Serializer):
    """Serializer for payment statistics"""
    total_requests = serializers.IntegerField()
    pending = serializers.IntegerField()
    partially_paid = serializers.IntegerField()
    paid = serializers.IntegerField()
    overdue = serializers.IntegerField()
    total_expected = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_collected = serializers.DecimalField(max_digits=15, decimal_places=2)
    collection_rate = serializers.FloatField()