from django.db import models


class Country(models.Model):
    """Country model - Kenya only for now"""
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=3, unique=True)  # KE
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Country'
        verbose_name_plural = 'Countries'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class County(models.Model):
    """Kenya County model - 47 counties"""
    country = models.ForeignKey(
        Country,
        on_delete=models.CASCADE,
        related_name='counties'
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'County'
        verbose_name_plural = 'Counties'
        ordering = ['name']
        unique_together = ['country', 'name']
    
    def __str__(self):
        return self.name


class SubCounty(models.Model):
    """Kenya Sub-County model"""
    county = models.ForeignKey(
        County,
        on_delete=models.CASCADE,
        related_name='sub_counties'
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Sub-County'
        verbose_name_plural = 'Sub-Counties'
        ordering = ['name']
        unique_together = ['county', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.county.name})"


class Ward(models.Model):
    """Kenya Ward model"""
    sub_county = models.ForeignKey(
        SubCounty,
        on_delete=models.CASCADE,
        related_name='wards'
    )
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Ward'
        verbose_name_plural = 'Wards'
        ordering = ['name']
        unique_together = ['sub_county', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.sub_county.name})"