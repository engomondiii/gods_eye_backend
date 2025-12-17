from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from gods_eye_backend.core.mixins import TimestampMixin
from gods_eye_backend.core.constants import (
    PAYMENT_STATUS,
    PAYMENT_STATUS_CHOICES,
    PAYMENT_FLEXIBILITY_CHOICES,
    MPESA_STATUS_CHOICES
)
from decimal import Decimal


class FeeStructure(TimestampMixin):
    """
    Fee structure template for schools
    """

    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='fee_structures'
    )
    name = models.CharField(
        max_length=200,
        help_text="Fee name (e.g., Tuition Fee, Exam Fee, Transport Fee)"
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
        help_text="Fee amount in KES"
    )
    is_recurring = models.BooleanField(
        default=False,
        help_text="Is this a recurring fee (e.g., per term)?"
    )
    frequency = models.CharField(
        max_length=50,
        blank=True,
        help_text="Frequency if recurring (e.g., term_1, term_2, term_3, annual)"
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Fee Structure'
        verbose_name_plural = 'Fee Structures'
        ordering = ['school', 'name']
        unique_together = ['school', 'name']

    def __str__(self):
        return f"{self.school.name} - {self.name} (KES {self.amount:,.2f})"


class PaymentRequest(TimestampMixin):
    """
    Payment request sent to guardians
    """

    student = models.ForeignKey(
        'students.Student',
        on_delete=models.CASCADE,
        related_name='payment_requests'
    )
    guardian = models.ForeignKey(
        'guardians.Guardian',
        on_delete=models.CASCADE,
        related_name='payment_requests'
    )
    school = models.ForeignKey(
        'schools.School',
        on_delete=models.CASCADE,
        related_name='payment_requests'
    )

    # Payment details
    title = models.CharField(
        max_length=200,
        help_text="Payment title (e.g., Term 1 Tuition Fee)"
    )
    description = models.TextField(blank=True)
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00')
    )

    # Status
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default=PAYMENT_STATUS.PENDING
    )

    # Flexibility
    flexibility = models.CharField(
        max_length=20,
        choices=PAYMENT_FLEXIBILITY_CHOICES,
        default='flexible'
    )
    minimum_payment = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Minimum amount for partial payment"
    )

    # Dates
    due_date = models.DateField(
        help_text="Payment due date"
    )
    created_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_payment_requests'
    )

    # Academic period
    academic_year = models.CharField(max_length=9, default='2025')
    term = models.CharField(max_length=10, default='term_1')

    class Meta:
        verbose_name = 'Payment Request'
        verbose_name_plural = 'Payment Requests'
        ordering = ['-created_at']
        indexes = [
            models.Index(
                fields=['student', 'status'],
                name='payreq_student_status_idx'
            ),
            models.Index(
                fields=['guardian', 'status'],
                name='payreq_guardian_status_idx'
            ),
            models.Index(
                fields=['school', 'due_date'],
                name='payreq_school_due_idx'
            ),
        ]

    def __str__(self):
        return f"{self.title} - {self.student.full_name} (KES {self.total_amount:,.2f})"

    @property
    def balance(self):
        """Calculate remaining balance"""
        return self.total_amount - self.amount_paid

    @property
    def is_overdue(self):
        """Check if payment is overdue"""
        from datetime import date
        return (
            self.status in [
                PAYMENT_STATUS.PENDING,
                PAYMENT_STATUS.PARTIALLY_PAID
            ]
            and self.due_date < date.today()
        )

    @property
    def payment_percentage(self):
        """Calculate percentage paid"""
        if self.total_amount > 0:
            return (self.amount_paid / self.total_amount) * 100
        return 0

    def update_status(self):
        """Update payment status based on amount paid"""
        if self.amount_paid >= self.total_amount:
            self.status = PAYMENT_STATUS.PAID
        elif self.amount_paid > 0:
            self.status = PAYMENT_STATUS.PARTIALLY_PAID
        else:
            self.status = PAYMENT_STATUS.PENDING

        if self.is_overdue and self.status != PAYMENT_STATUS.PAID:
            self.status = PAYMENT_STATUS.OVERDUE

        self.save()


class Payment(TimestampMixin):
    """
    Individual payment transaction
    """

    PAYMENT_METHOD_CHOICES = [
        ('mpesa', 'M-Pesa'),
        ('bank_transfer', 'Bank Transfer'),
        ('cash', 'Cash'),
        ('cheque', 'Cheque'),
        ('card', 'Card'),
    ]

    payment_request = models.ForeignKey(
        PaymentRequest,
        on_delete=models.CASCADE,
        related_name='payments'
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES
    )

    # Transaction details
    transaction_id = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique transaction reference"
    )
    mpesa_receipt = models.CharField(
        max_length=100,
        blank=True,
        help_text="M-Pesa receipt number"
    )
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        help_text="Phone number used for payment"
    )

    # Status
    status = models.CharField(
        max_length=20,
        choices=MPESA_STATUS_CHOICES,
        default='pending'
    )

    # Verification
    verified_by = models.ForeignKey(
        'authentication.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='verified_payments'
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    # Notes
    notes = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']
        indexes = [
            models.Index(
                fields=['transaction_id'],
                name='payment_txn_idx'
            ),
            models.Index(
                fields=['payment_request', 'status'],
                name='payment_req_status_idx'
            ),
        ]

    def __str__(self):
        return f"{self.transaction_id} - KES {self.amount:,.2f}"

    def verify_payment(self, verified_by):
        """Mark payment as verified"""
        if self.status == 'pending':
            self.status = 'completed'
            self.verified_by = verified_by
            self.verified_at = timezone.now()
            self.save()

            self.payment_request.amount_paid += self.amount
            self.payment_request.update_status()


class MPesaTransaction(TimestampMixin):
    """
    M-Pesa STK Push transaction tracking
    """

    payment_request = models.ForeignKey(
        PaymentRequest,
        on_delete=models.CASCADE,
        related_name='mpesa_transactions',
        null=True,
        blank=True
    )

    merchant_request_id = models.CharField(
        max_length=100,
        unique=True,
        help_text="Merchant Request ID from M-Pesa"
    )
    checkout_request_id = models.CharField(
        max_length=100,
        unique=True,
        help_text="Checkout Request ID from M-Pesa"
    )

    phone_number = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    account_reference = models.CharField(
        max_length=100,
        help_text="Payment request ID or student admission number"
    )
    transaction_desc = models.CharField(max_length=200)

    response_code = models.CharField(max_length=10, blank=True)
    response_description = models.TextField(blank=True)
    customer_message = models.TextField(blank=True)

    mpesa_receipt = models.CharField(max_length=100, blank=True)
    transaction_date = models.DateTimeField(null=True, blank=True)
    result_code = models.CharField(max_length=10, blank=True)
    result_desc = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=MPESA_STATUS_CHOICES,
        default='pending'
    )

    class Meta:
        verbose_name = 'M-Pesa Transaction'
        verbose_name_plural = 'M-Pesa Transactions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.checkout_request_id} - {self.phone_number} - KES {self.amount:,.2f}"
