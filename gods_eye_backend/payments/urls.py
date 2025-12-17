from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.payments.views import (
    FeeStructureViewSet,
    PaymentRequestViewSet,
    PaymentViewSet,
    MPesaViewSet
)

app_name = 'payments'

router = DefaultRouter()
router.register(r'fee-structures', FeeStructureViewSet, basename='fee-structure')
router.register(r'requests', PaymentRequestViewSet, basename='payment-request')
router.register(r'payments', PaymentViewSet, basename='payment')
router.register(r'mpesa', MPesaViewSet, basename='mpesa')

urlpatterns = [
    path('', include(router.urls)),
]