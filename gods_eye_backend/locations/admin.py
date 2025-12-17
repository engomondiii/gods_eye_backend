from django.contrib import admin
from gods_eye_backend.locations.models import Country, County, SubCounty, Ward


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at']


@admin.register(County)
class CountyAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'country', 'created_at']
    list_filter = ['country']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at']


@admin.register(SubCounty)
class SubCountyAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'county', 'created_at']
    list_filter = ['county']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at']


@admin.register(Ward)
class WardAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'sub_county', 'created_at']
    list_filter = ['sub_county__county']
    search_fields = ['name', 'code']
    readonly_fields = ['created_at']