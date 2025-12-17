from django.urls import path, include
from rest_framework.routers import DefaultRouter
from gods_eye_backend.locations.views import (
    CountryViewSet,
    CountyViewSet,
    SubCountyViewSet,
    WardViewSet
)

app_name = 'locations'

router = DefaultRouter()
router.register(r'countries', CountryViewSet, basename='country')
router.register(r'counties', CountyViewSet, basename='county')
router.register(r'sub-counties', SubCountyViewSet, basename='subcounty')
router.register(r'wards', WardViewSet, basename='ward')

urlpatterns = [
    path('', include(router.urls)),
]