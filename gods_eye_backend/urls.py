from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # ✅ Phases 3, 4, 5 (Complete)
    path('api/auth/', include('gods_eye_backend.authentication.urls')),
    path('api/users/', include('gods_eye_backend.users.urls')),
    path('api/locations/', include('gods_eye_backend.locations.urls')),
    path('api/schools/', include('gods_eye_backend.schools.urls')),
    path('api/teachers/', include('gods_eye_backend.teachers.urls')),
    path('api/students/', include('gods_eye_backend.students.urls')),
    path('api/guardians/', include('gods_eye_backend.guardians.urls')),
    
    # ✅ Phase 6 - Attendance System (Complete)
    path('api/attendance/', include('gods_eye_backend.attendance.urls')),
    path('api/qrcodes/', include('gods_eye_backend.qrcodes.urls')),
    path('api/biometrics/', include('gods_eye_backend.biometrics.urls')),
    path('api/otc/', include('gods_eye_backend.otc.urls')),
    
    # ✅ Phase 7 - Payments & Notifications (Complete)
    path('api/payments/', include('gods_eye_backend.payments.urls')),
    path('api/notifications/', include('gods_eye_backend.notifications.urls')),
    
    # ✅ Phase 8 - Reports & Analytics (NEW - Complete)
    path('api/reports/', include('gods_eye_backend.reports.urls')),           # ✅ NEW
    path('api/analytics/', include('gods_eye_backend.analytics.urls')),       # ✅ NEW
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)