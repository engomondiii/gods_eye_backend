from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import date, timedelta
from gods_eye_backend.payments.models import (
    FeeStructure,
    PaymentRequest,
    Payment,
    MPesaTransaction
)
from gods_eye_backend.payments.serializers import (
    FeeStructureSerializer,
    PaymentRequestSerializer,
    PaymentRequestCreateSerializer,
    PaymentSerializer,
    MPesaInitiateSerializer,
    MPesaTransactionSerializer,
    PaymentStatisticsSerializer
)
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher, IsGuardian
from gods_eye_backend.core.mixins import SchoolFilterMixin


class FeeStructureViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Fee Structure operations
    """
    queryset = FeeStructure.objects.all()
    serializer_class = FeeStructureSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['school', 'is_recurring', 'is_active']
    search_fields = ['name', 'description']
    ordering = ['name']
    
    def get_permissions(self):
        """Only school staff can manage fee structures"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSuperAdmin() | IsSchoolAdmin()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()


class PaymentRequestViewSet(SchoolFilterMixin, viewsets.ModelViewSet):
    """
    ViewSet for Payment Request operations
    
    Endpoints:
    - GET /api/payments/requests/ - List payment requests
    - POST /api/payments/requests/ - Create payment request
    - GET /api/payments/requests/{id}/ - Get payment details
    - PUT/PATCH /api/payments/requests/{id}/ - Update payment request
    - DELETE /api/payments/requests/{id}/ - Delete payment request
    - GET /api/payments/requests/my_payments/ - Guardian's payment requests
    - GET /api/payments/requests/overdue/ - Overdue payments
    - GET /api/payments/requests/statistics/ - Payment statistics
    - POST /api/payments/requests/bulk_create/ - Bulk create requests
    """
    queryset = PaymentRequest.objects.select_related(
        'student', 'guardian', 'school', 'created_by'
    ).all()
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['student', 'guardian', 'school', 'status', 'academic_year', 'term']
    search_fields = ['title', 'student__first_name', 'student__last_name']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentRequestCreateSerializer
        return PaymentRequestSerializer
    
    def get_permissions(self):
        """
        School staff can create/update
        Guardians can view their own
        """
        if self.action in ['create', 'update', 'partial_update', 'destroy', 'bulk_create']:
            return [IsSuperAdmin() | IsSchoolAdmin() | IsTeacher()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            # Guardians see only their payment requests
            return queryset.filter(guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    def perform_create(self, serializer):
        """Set created_by on creation"""
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def my_payments(self, request):
        """
        Get guardian's payment requests
        GET /api/payments/requests/my_payments/
        """
        if not request.user.is_guardian:
            return Response(
                {'error': 'Only guardians can access this endpoint'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        guardian = request.user.guardian_profile
        payments = PaymentRequest.objects.filter(guardian=guardian)
        
        serializer = self.get_serializer(payments, many=True)
        
        # Calculate statistics
        total = payments.count()
        pending = payments.filter(status='pending').count()
        paid = payments.filter(status='paid').count()
        overdue = payments.filter(status='overdue').count()
        
        total_amount = payments.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        amount_paid = payments.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
        
        return Response({
            'count': total,
            'statistics': {
                'total': total,
                'pending': pending,
                'paid': paid,
                'overdue': overdue,
                'total_amount': total_amount,
                'amount_paid': amount_paid,
                'balance': total_amount - amount_paid
            },
            'payments': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def overdue(self, request):
        """
        Get overdue payment requests
        GET /api/payments/requests/overdue/
        """
        queryset = self.filter_queryset(self.get_queryset())
        overdue_payments = queryset.filter(
            status__in=['pending', 'partially_paid'],
            due_date__lt=date.today()
        )
        
        serializer = self.get_serializer(overdue_payments, many=True)
        
        return Response({
            'count': overdue_payments.count(),
            'payments': serializer.data
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Get payment statistics
        GET /api/payments/requests/statistics/
        """
        queryset = self.filter_queryset(self.get_queryset())
        
        total_requests = queryset.count()
        pending = queryset.filter(status='pending').count()
        partially_paid = queryset.filter(status='partially_paid').count()
        paid = queryset.filter(status='paid').count()
        overdue = queryset.filter(status='overdue').count()
        
        total_expected = queryset.aggregate(Sum('total_amount'))['total_amount__sum'] or 0
        total_collected = queryset.aggregate(Sum('amount_paid'))['amount_paid__sum'] or 0
        
        collection_rate = (total_collected / total_expected * 100) if total_expected > 0 else 0
        
        data = {
            'total_requests': total_requests,
            'pending': pending,
            'partially_paid': partially_paid,
            'paid': paid,
            'overdue': overdue,
            'total_expected': total_expected,
            'total_collected': total_collected,
            'collection_rate': round(collection_rate, 2)
        }
        
        serializer = PaymentStatisticsSerializer(data)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'])
    def bulk_create(self, request):
        """
        Bulk create payment requests
        POST /api/payments/requests/bulk_create/
        Body: {
            "students": [1, 2, 3],
            "title": "Term 1 Tuition Fee",
            "total_amount": 15000,
            "due_date": "2025-02-15"
        }
        """
        from gods_eye_backend.students.models import Student
        
        student_ids = request.data.get('students', [])
        title = request.data.get('title')
        description = request.data.get('description', '')
        total_amount = request.data.get('total_amount')
        due_date = request.data.get('due_date')
        flexibility = request.data.get('flexibility', 'flexible')
        minimum_payment = request.data.get('minimum_payment')
        
        if not all([student_ids, title, total_amount, due_date]):
            return Response(
                {'error': 'students, title, total_amount, and due_date are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        students = Student.objects.filter(id__in=student_ids)
        created_count = 0
        requests = []
        
        for student in students:
            # Get primary guardian
            primary_link = student.guardian_links.filter(is_primary=True).first()
            if not primary_link:
                continue
            
            payment_request = PaymentRequest.objects.create(
                student=student,
                guardian=primary_link.guardian,
                school=student.school,
                title=title,
                description=description,
                total_amount=total_amount,
                flexibility=flexibility,
                minimum_payment=minimum_payment,
                due_date=due_date,
                created_by=request.user,
                academic_year=student.school.settings.academic_year,
                term=student.school.settings.current_term
            )
            
            requests.append(payment_request)
            created_count += 1
        
        serializer = PaymentRequestSerializer(requests, many=True)
        
        return Response({
            'message': f'Created {created_count} payment requests',
            'count': created_count,
            'requests': serializer.data
        }, status=status.HTTP_201_CREATED)


class PaymentViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Payment operations
    """
    queryset = Payment.objects.select_related('payment_request', 'verified_by').all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['payment_request', 'payment_method', 'status']
    ordering = ['-created_at']
    
    def get_permissions(self):
        """School staff can verify payments"""
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSuperAdmin() | IsSchoolAdmin() | IsTeacher()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif user.is_guardian:
            # Guardians see payments for their requests
            return queryset.filter(payment_request__guardian__user=user)
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(payment_request__school=user.school)
        
        return queryset.none()
    
    @action(detail=True, methods=['post'])
    def verify(self, request, pk=None):
        """
        Verify a payment
        POST /api/payments/payments/{id}/verify/
        """
        payment = self.get_object()
        
        if payment.status != 'pending':
            return Response(
                {'error': 'Payment is not pending verification'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        payment.verify_payment(verified_by=request.user)
        
        serializer = self.get_serializer(payment)
        return Response({
            'message': 'Payment verified successfully',
            'payment': serializer.data
        }, status=status.HTTP_200_OK)


class MPesaViewSet(viewsets.ViewSet):
    """
    ViewSet for M-Pesa operations
    
    Endpoints:
    - POST /api/payments/mpesa/initiate/ - Initiate STK Push
    - POST /api/payments/mpesa/callback/ - M-Pesa callback (webhook)
    - GET /api/payments/mpesa/query/?checkout_request_id=XXX - Query transaction status
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['post'])
    def initiate(self, request):
        """
        Initiate M-Pesa STK Push
        POST /api/payments/mpesa/initiate/
        Body: {
            "payment_request": 1,
            "phone_number": "254712345678",
            "amount": 5000
        }
        """
        serializer = MPesaInitiateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        payment_request_id = serializer.validated_data['payment_request']
        phone_number = serializer.validated_data['phone_number']
        amount = serializer.validated_data['amount']
        
        try:
            payment_request = PaymentRequest.objects.get(id=payment_request_id)
        except PaymentRequest.DoesNotExist:
            return Response(
                {'error': 'Payment request not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if amount exceeds balance
        if amount > payment_request.balance:
            return Response(
                {'error': f'Amount exceeds balance of KES {payment_request.balance:,.2f}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check minimum payment
        if payment_request.minimum_payment and amount < payment_request.minimum_payment:
            return Response(
                {'error': f'Amount is less than minimum payment of KES {payment_request.minimum_payment:,.2f}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # TODO: Implement actual M-Pesa STK Push integration
        # For now, create a simulated transaction
        import uuid
        merchant_request_id = f"MR-{uuid.uuid4().hex[:10]}"
        checkout_request_id = f"ws_CO_{timezone.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:6]}"
        
        mpesa_transaction = MPesaTransaction.objects.create(
            payment_request=payment_request,
            merchant_request_id=merchant_request_id,
            checkout_request_id=checkout_request_id,
            phone_number=phone_number,
            amount=amount,
            account_reference=payment_request.student.admission_number,
            transaction_desc=f"Payment for {payment_request.title}",
            response_code="0",
            response_description="Success. Request accepted for processing",
            customer_message="Success. Request accepted for processing",
            status='pending'
        )
        
        serializer = MPesaTransactionSerializer(mpesa_transaction)
        
        return Response({
            'message': 'STK Push initiated successfully',
            'transaction': serializer.data,
            'note': 'This is a simulated transaction. Implement actual M-Pesa integration in production.'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def callback(self, request):
        """
        M-Pesa callback endpoint (webhook)
        POST /api/payments/mpesa/callback/
        
        This endpoint receives callbacks from M-Pesa after STK Push
        """
        # TODO: Implement M-Pesa callback processing
        # Parse callback data and update transaction status
        
        callback_data = request.data
        
        # Log callback for debugging
        import json
        print("M-Pesa Callback Received:")
        print(json.dumps(callback_data, indent=2))
        
        return Response({
            'ResultCode': 0,
            'ResultDesc': 'Callback received successfully'
        }, status=status.HTTP_200_OK)
    
    @action(detail=False, methods=['get'])
    def query(self, request):
        """
        Query M-Pesa transaction status
        GET /api/payments/mpesa/query/?checkout_request_id=XXX
        """
        checkout_request_id = request.query_params.get('checkout_request_id')
        
        if not checkout_request_id:
            return Response(
                {'error': 'checkout_request_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            transaction = MPesaTransaction.objects.get(checkout_request_id=checkout_request_id)
        except MPesaTransaction.DoesNotExist:
            return Response(
                {'error': 'Transaction not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = MPesaTransactionSerializer(transaction)
        return Response(serializer.data, status=status.HTTP_200_OK)