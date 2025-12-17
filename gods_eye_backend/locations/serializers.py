from rest_framework import serializers
from gods_eye_backend.locations.models import Country, County, SubCounty, Ward


class CountrySerializer(serializers.ModelSerializer):
    """Country serializer"""
    class Meta:
        model = Country
        fields = ['id', 'name', 'code', 'created_at']
        read_only_fields = ['id', 'created_at']


class WardSerializer(serializers.ModelSerializer):
    """Ward serializer"""
    class Meta:
        model = Ward
        fields = ['id', 'sub_county', 'name', 'code', 'created_at']
        read_only_fields = ['id', 'created_at']


class SubCountySerializer(serializers.ModelSerializer):
    """Sub-County serializer with optional wards"""
    wards = WardSerializer(many=True, read_only=True)
    
    class Meta:
        model = SubCounty
        fields = ['id', 'county', 'name', 'code', 'wards', 'created_at']
        read_only_fields = ['id', 'created_at']


class CountySerializer(serializers.ModelSerializer):
    """County serializer with optional sub-counties"""
    sub_counties = SubCountySerializer(many=True, read_only=True)
    
    class Meta:
        model = County
        fields = ['id', 'country', 'name', 'code', 'sub_counties', 'created_at']
        read_only_fields = ['id', 'created_at']