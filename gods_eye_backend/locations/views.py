from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from gods_eye_backend.locations.models import Country, County, SubCounty, Ward
from gods_eye_backend.locations.serializers import (
    CountrySerializer,
    CountySerializer,
    SubCountySerializer,
    WardSerializer
)


class CountryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for countries (Read-only)
    GET /api/locations/countries/
    """
    queryset = Country.objects.all()
    serializer_class = CountrySerializer
    permission_classes = [permissions.AllowAny]


class CountyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for counties (Read-only)
    GET /api/locations/counties/
    GET /api/locations/counties/?country=1
    """
    queryset = County.objects.all()
    serializer_class = CountySerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['country']
    search_fields = ['name', 'code']
    ordering_fields = ['name']
    ordering = ['name']


class SubCountyViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for sub-counties (Read-only)
    GET /api/locations/sub-counties/
    GET /api/locations/sub-counties/?county=1
    """
    queryset = SubCounty.objects.all()
    serializer_class = SubCountySerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['county']
    search_fields = ['name', 'code']
    ordering_fields = ['name']
    ordering = ['name']


class WardViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet for wards (Read-only)
    GET /api/locations/wards/
    GET /api/locations/wards/?sub_county=1
    """
    queryset = Ward.objects.all()
    serializer_class = WardSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['sub_county']
    search_fields = ['name', 'code']
    ordering_fields = ['name']
    ordering = ['name']