from django.db import models
from django.contrib.auth.models import User

class VolunteerProfile(models.Model):
    SKILL_CHOICES = [
        ('medical', 'Medical'),
        ('rescue', 'Rescue'),
        ('logistics', 'Logistics'),
        ('transport', 'Transport'),
        ('firefighting', 'Firefighting'),
        ('counseling', 'Counseling'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='volunteer_profile')
    skills = models.JSONField(default=list, help_text='List of skill tags')
    organization = models.CharField(max_length=200, blank=True, help_text='NGO or organization name')
    current_latitude = models.FloatField(null=True, blank=True)
    current_longitude = models.FloatField(null=True, blank=True)
    is_available = models.BooleanField(default=True)
    last_location_update = models.DateTimeField(auto_now=True)
    total_incidents_resolved = models.PositiveIntegerField(default=0)
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.organization or 'Independent'}"
    
    class Meta:
        ordering = ['-is_available', '-total_incidents_resolved']
