from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from datetime import datetime, date, timedelta
from gods_eye_backend.analytics.models import (
    DailyAnalytics,
    WeeklyAnalytics,
    MonthlyAnalytics
)
from gods_eye_backend.analytics.serializers import (
    DailyAnalyticsSerializer,
    WeeklyAnalyticsSerializer,
    MonthlyAnalyticsSerializer,
    DashboardMetricsSerializer,
    ComparativeAnalyticsSerializer
)
from gods_eye_backend.analytics.utils import (
    calculate_dashboard_metrics,
    calculate_comparative_analytics,
    get_top_performers
)
from gods_eye_backend.authentication.permissions import IsSuperAdmin, IsSchoolAdmin, IsTeacher
from gods_eye_backend.core.mixins import SchoolFilterMixin


class DailyAnalyticsViewSet(SchoolFilterMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Daily Analytics (read-only)
    
    Endpoints:
    - GET /api/analytics/daily/ - List daily analytics
    - GET /api/analytics/daily/{id}/ - Get daily analytics details
    - GET /api/analytics/daily/by_date/?date=YYYY-MM-DD - Get analytics for specific date
    - GET /api/analytics/daily/date_range/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD - Get range
    """
    queryset = DailyAnalytics.objects.select_related('school').all()
    serializer_class = DailyAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['school', 'date']
    ordering = ['-date']
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['get'])
    def by_date(self, request):
        """
        Get analytics for a specific date
        GET /api/analytics/daily/by_date/?date=2025-01-15
        """
        date_str = request.query_params.get('date')
        
        if not date_str:
            return Response(
                {'error': 'date parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        analytics = queryset.filter(date=target_date).first()
        
        if not analytics:
            return Response(
                {'error': 'No analytics found for this date'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(analytics)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def date_range(self, request):
        """
        Get analytics for a date range
        GET /api/analytics/daily/date_range/?start_date=2025-01-01&end_date=2025-01-31
        """
        start_date_str = request.query_params.get('start_date')
        end_date_str = request.query_params.get('end_date')
        
        if not start_date_str or not end_date_str:
            return Response(
                {'error': 'start_date and end_date parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        queryset = self.filter_queryset(self.get_queryset())
        analytics = queryset.filter(date__gte=start_date, date__lte=end_date)
        
        serializer = self.get_serializer(analytics, many=True)
        
        return Response({
            'count': analytics.count(),
            'start_date': str(start_date),
            'end_date': str(end_date),
            'analytics': serializer.data
        })


class WeeklyAnalyticsViewSet(SchoolFilterMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Weekly Analytics (read-only)
    """
    queryset = WeeklyAnalytics.objects.select_related('school').all()
    serializer_class = WeeklyAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['school', 'year', 'week_number']
    ordering = ['-year', '-week_number']
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['get'])
    def current_week(self, request):
        """
        Get current week analytics
        GET /api/analytics/weekly/current_week/
        """
        today = date.today()
        current_year = today.year
        current_week = today.isocalendar()[1]
        
        queryset = self.filter_queryset(self.get_queryset())
        analytics = queryset.filter(
            year=current_year,
            week_number=current_week
        ).first()
        
        if not analytics:
            return Response(
                {'message': 'No analytics found for current week'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(analytics)
        return Response(serializer.data)


class MonthlyAnalyticsViewSet(SchoolFilterMixin, viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for Monthly Analytics (read-only)
    """
    queryset = MonthlyAnalytics.objects.select_related('school').all()
    serializer_class = MonthlyAnalyticsSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ['school', 'year', 'month']
    ordering = ['-year', '-month']
    
    def get_queryset(self):
        """Filter based on user role"""
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_superadmin:
            return queryset
        elif hasattr(user, 'school') and user.school:
            return queryset.filter(school=user.school)
        
        return queryset.none()
    
    @action(detail=False, methods=['get'])
    def current_month(self, request):
        """
        Get current month analytics
        GET /api/analytics/monthly/current_month/
        """
        today = date.today()
        current_year = today.year
        current_month = today.month
        
        queryset = self.filter_queryset(self.get_queryset())
        analytics = queryset.filter(
            year=current_year,
            month=current_month
        ).first()
        
        if not analytics:
            return Response(
                {'message': 'No analytics found for current month'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        serializer = self.get_serializer(analytics)
        return Response(serializer.data)


class DashboardViewSet(viewsets.ViewSet):
    """
    ViewSet for Dashboard metrics and real-time analytics
    
    Endpoints:
    - GET /api/analytics/dashboard/metrics/ - Get dashboard metrics
    - GET /api/analytics/dashboard/comparative/?period=week - Get comparative analytics
    - GET /api/analytics/dashboard/top_performers/?metric=attendance - Get top performers
    - GET /api/analytics/dashboard/trends/?days=30 - Get trends
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def metrics(self, request):
        """
        Get real-time dashboard metrics
        GET /api/analytics/dashboard/metrics/
        """
        user = request.user
        
        # Get school
        if user.is_superadmin:
            school_id = request.query_params.get('school')
            if not school_id:
                return Response(
                    {'error': 'school parameter is required for super admin'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            from gods_eye_backend.schools.models import School
            school = School.objects.get(id=school_id)
        else:
            school = user.school
        
        # Calculate metrics
        metrics = calculate_dashboard_metrics(school)
        
        serializer = DashboardMetricsSerializer(metrics)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def comparative(self, request):
        """
        Get comparative analytics
        GET /api/analytics/dashboard/comparative/?period=week
        """
        user = request.user
        period = request.query_params.get('period', 'week')
        
        if period not in ['week', 'month', 'year']:
            return Response(
                {'error': 'period must be week, month, or year'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get school
        if user.is_superadmin:
            school_id = request.query_params.get('school')
            if not school_id:
                return Response(
                    {'error': 'school parameter is required for super admin'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            from gods_eye_backend.schools.models import School
            school = School.objects.get(id=school_id)
        else:
            school = user.school
        
        # Calculate comparative analytics
        comparison = calculate_comparative_analytics(school, period)
        
        serializer = ComparativeAnalyticsSerializer(comparison)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def top_performers(self, request):
        """
        Get top performing students
        GET /api/analytics/dashboard/top_performers/?metric=attendance&limit=10
        """
        user = request.user
        metric = request.query_params.get('metric', 'attendance')
        limit = int(request.query_params.get('limit', 10))
        
        if metric not in ['attendance', 'payment']:
            return Response(
                {'error': 'metric must be attendance or payment'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get school
        if user.is_superadmin:
            school_id = request.query_params.get('school')
            if not school_id:
                return Response(
                    {'error': 'school parameter is required for super admin'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            from gods_eye_backend.schools.models import School
            school = School.objects.get(id=school_id)
        else:
            school = user.school
        
        # Get top performers
        top_performers = get_top_performers(school, metric, limit)
        
        return Response({
            'metric': metric,
            'limit': limit,
            'count': len(top_performers),
            'top_performers': top_performers
        })
    
    @action(detail=False, methods=['get'])
    def trends(self, request):
        """
        Get trends over time
        GET /api/analytics/dashboard/trends/?days=30
        """
        from gods_eye_backend.attendance.models import AttendanceRecord
        from gods_eye_backend.payments.models import Payment
        
        user = request.user
        days = int(request.query_params.get('days', 30))
        
        if days > 365:
            return Response(
                {'error': 'days cannot exceed 365'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get school
        if user.is_superadmin:
            school_id = request.query_params.get('school')
            if not school_id:
                return Response(
                    {'error': 'school parameter is required for super admin'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            from gods_eye_backend.schools.models import School
            school = School.objects.get(id=school_id)
        else:
            school = user.school
        
        today = date.today()
        start_date = today - timedelta(days=days-1)
        
        # Attendance trend
        attendance_trend = []
        for i in range(days):
            trend_date = start_date + timedelta(days=i)
            day_attendance = AttendanceRecord.objects.filter(
                school=school,
                date=trend_date
            )
            
            day_total = day_attendance.count()
            day_present = day_attendance.filter(status='present').count()
            day_rate = (day_present / day_total * 100) if day_total > 0 else 0
            
            attendance_trend.append({
                'date': str(trend_date),
                'total': day_total,
                'present': day_present,
                'rate': round(day_rate, 2)
            })
        
        # Payment trend
        payment_trend = []
        for i in range(days):
            trend_date = start_date + timedelta(days=i)
            day_payments = Payment.objects.filter(
                payment_request__school=school,
                created_at__date=trend_date,
                status='completed'
            )
            
            day_collected = day_payments.aggregate(Sum('amount'))['amount__sum'] or 0
            
            payment_trend.append({
                'date': str(trend_date),
                'collected': float(day_collected),
                'count': day_payments.count()
            })
        
        return Response({
            'period': {
                'start_date': str(start_date),
                'end_date': str(today),
                'days': days
            },
            'attendance_trend': attendance_trend,
            'payment_trend': payment_trend
        })


from django.db.models import Sum