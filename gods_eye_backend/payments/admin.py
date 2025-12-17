from django.contrib import admin
from django.utils.html import format_html
from gods_eye_backend.payments.models import (
    FeeStructure,
    PaymentRequest,
    Payment,
    MPesaTransaction
)


@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'school', 'amount_display', 'is_recurring',
        'frequency', 'active_badge'
    ]
    list_filter = ['school', 'is_recurring', 'is_active']
    search_fields = ['name', 'description']
    
    fieldsets = (
        ('Fee Details', {
            'fields': ('school', 'name', 'amount', 'description')
        }),
        ('Recurrence', {
            'fields': ('is_recurring', 'frequency')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )
    
    def amount_display(self, obj):
        """Display amount with KES formatting"""
        return format_html(
            '<span style="font-weight: bold; color: #28A745;">KES {:,.2f}</span>',
            obj.amount
        )
    amount_display.short_description = 'Amount'
    
    def active_badge(self, obj):
        """Display active status"""
        if obj.is_active:
            return format_html('<span style="color: #28A745;">✓ Active</span>')
        return format_html('<span style="color: #DC3545;">✗ Inactive</span>')
    active_badge.short_description = 'Status'


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ['amount', 'payment_method', 'transaction_id', 'status', 'created_at']
    readonly_fields = ['created_at']
    can_delete = False


@admin.register(PaymentRequest)
class PaymentRequestAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'student', 'guardian', 'total_amount_display',
        'amount_paid_display', 'balance_display', 'status_badge',
        'due_date', 'overdue_badge'
    ]
    list_filter = ['status', 'flexibility', 'school', 'due_date', 'academic_year', 'term']
    search_fields = [
        'title', 'student__first_name', 'student__last_name',
        'guardian__user__first_name', 'guardian__user__last_name'
    ]
    readonly_fields = ['balance', 'payment_percentage', 'created_at', 'updated_at']
    date_hierarchy = 'due_date'
    
    fieldsets = (
        ('Payment Details', {
            'fields': ('title', 'description', 'student', 'guardian', 'school')
        }),
        ('Amounts', {
            'fields': (
                'total_amount', 'amount_paid', 'balance',
                'flexibility', 'minimum_payment', 'payment_percentage'
            )
        }),
        ('Status & Dates', {
            'fields': ('status', 'due_date')
        }),
        ('Academic Period', {
            'fields': ('academic_year', 'term')
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [PaymentInline]
    
    actions = ['mark_as_paid', 'mark_as_overdue']
    
    def total_amount_display(self, obj):
        """Display total amount"""
        return format_html(
            '<span style="font-weight: bold;">KES {:,.2f}</span>',
            obj.total_amount
        )
    total_amount_display.short_description = 'Total Amount'
    
    def amount_paid_display(self, obj):
        """Display amount paid"""
        return format_html(
            '<span style="color: #28A745; font-weight: bold;">KES {:,.2f}</span>',
            obj.amount_paid
        )
    amount_paid_display.short_description = 'Amount Paid'
    
    def balance_display(self, obj):
        """Display balance"""
        balance = obj.balance
        color = '#DC3545' if balance > 0 else '#28A745'
        return format_html(
            '<span style="color: {}; font-weight: bold;">KES {:,.2f}</span>',
            color, balance
        )
    balance_display.short_description = 'Balance'
    
    def status_badge(self, obj):
        """Display status with badge"""
        colors = {
            'pending': '#FFA500',
            'partially_paid': '#17A2B8',
            'paid': '#28A745',
            'overdue': '#DC3545',
            'cancelled': '#6C757D',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            colors.get(obj.status, '#6C757D'),
            obj.get_status_display().upper()
        )
    status_badge.short_description = 'Status'
    
    def overdue_badge(self, obj):
        """Display overdue status"""
        if obj.is_overdue:
            return format_html(
                '<span style="color: #DC3545; font-weight: bold;">⚠️ OVERDUE</span>'
            )
        return format_html('<span style="color: #28A745;">✓ On Time</span>')
    overdue_badge.short_description = 'Due Status'
    
    def mark_as_paid(self, request, queryset):
        """Bulk mark as paid"""
        for payment_request in queryset:
            payment_request.status = 'paid'
            payment_request.amount_paid = payment_request.total_amount
            payment_request.save()
        
        self.message_user(request, f'{queryset.count()} payment(s) marked as paid.')
    mark_as_paid.short_description = 'Mark selected as paid'
    
    def mark_as_overdue(self, request, queryset):
        """Bulk mark as overdue"""
        updated = queryset.update(status='overdue')
        self.message_user(request, f'{updated} payment(s) marked as overdue.')
    mark_as_overdue.short_description = 'Mark selected as overdue'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = [
        'transaction_id', 'payment_request', 'amount_display',
        'payment_method_badge', 'status_badge', 'verified_badge',
        'created_at'
    ]
    list_filter = ['payment_method', 'status', 'created_at']
    search_fields = ['transaction_id', 'mpesa_receipt', 'phone_number']
    readonly_fields = ['verified_by', 'verified_at', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Payment Details', {
            'fields': ('payment_request', 'amount', 'payment_method')
        }),
        ('Transaction Info', {
            'fields': ('transaction_id', 'mpesa_receipt', 'phone_number')
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Verification', {
            'fields': ('verified_by', 'verified_at')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['verify_payments']
    
    def amount_display(self, obj):
        """Display amount"""
        return format_html(
            '<span style="font-weight: bold; color: #28A745;">KES {:,.2f}</span>',
            obj.amount
        )
    amount_display.short_description = 'Amount'
    
    def payment_method_badge(self, obj):
        """Display payment method"""
        colors = {
            'mpesa': '#28A745',
            'bank_transfer': '#007BFF',
            'cash': '#FFA500',
            'cheque': '#6F42C1',
            'card': '#17A2B8',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px;">{}</span>',
            colors.get(obj.payment_method, '#6C757D'),
            obj.get_payment_method_display()
        )
    payment_method_badge.short_description = 'Method'
    
    def status_badge(self, obj):
        """Display status"""
        colors = {
            'pending': '#FFA500',
            'completed': '#28A745',
            'failed': '#DC3545',
            'cancelled': '#6C757D',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#6C757D'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'
    
    def verified_badge(self, obj):
        """Display verification status"""
        if obj.verified_at:
            return format_html(
                '<span style="color: #28A745; font-weight: bold;">✓ Verified</span>'
            )
        return format_html('<span style="color: #FFA500;">⏳ Pending</span>')
    verified_badge.short_description = 'Verified'
    
    def verify_payments(self, request, queryset):
        """Bulk verify payments"""
        for payment in queryset.filter(status='pending'):
            payment.verify_payment(verified_by=request.user)
        
        self.message_user(request, f'{queryset.count()} payment(s) verified.')
    verify_payments.short_description = 'Verify selected payments'


@admin.register(MPesaTransaction)
class MPesaTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'checkout_request_id', 'phone_number', 'amount_display',
        'status_badge', 'mpesa_receipt', 'created_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = [
        'checkout_request_id', 'merchant_request_id',
        'phone_number', 'mpesa_receipt'
    ]
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Transaction IDs', {
            'fields': (
                'payment_request', 'merchant_request_id',
                'checkout_request_id'
            )
        }),
        ('Transaction Details', {
            'fields': (
                'phone_number', 'amount', 'account_reference',
                'transaction_desc'
            )
        }),
        ('Response', {
            'fields': (
                'response_code', 'response_description',
                'customer_message'
            )
        }),
        ('Callback Data', {
            'fields': (
                'mpesa_receipt', 'transaction_date',
                'result_code', 'result_desc'
            )
        }),
        ('Status', {
            'fields': ('status',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def amount_display(self, obj):
        """Display amount"""
        return format_html(
            '<span style="font-weight: bold;">KES {:,.2f}</span>',
            obj.amount
        )
    amount_display.short_description = 'Amount'
    
    def status_badge(self, obj):
        """Display status"""
        colors = {
            'pending': '#FFA500',
            'completed': '#28A745',
            'failed': '#DC3545',
            'cancelled': '#6C757D',
        }
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            colors.get(obj.status, '#6C757D'),
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'