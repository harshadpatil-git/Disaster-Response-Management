from django.db import models
from django.contrib.auth.models import User
from incidents.models import Incident

class NearbyFeature(models.Model):
    FEATURE_TYPES = [
        ('shelter', 'Emergency Shelter'),
        ('hospital', 'Hospital'),
        ('high_ground', 'High Ground / Elevated Area'),
        ('fire_station', 'Fire Station'),
        ('police_station', 'Police Station'),
        ('open_ground', 'Open Ground / Assembly Point'),
        ('landmark', 'Landmark'),
        ('water_source', 'Water Source'),
    ]
    name = models.CharField(max_length=200)
    feature_type = models.CharField(max_length=20, choices=FEATURE_TYPES)
    latitude = models.FloatField()
    longitude = models.FloatField()
    capacity = models.PositiveIntegerField(null=True, blank=True, help_text="Capacity in number of people")
    description = models.TextField(blank=True)
    contact_info = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.name} ({self.get_feature_type_display()})"

    class Meta:
        ordering = ['name']

class RescuePlanLog(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='rescue_plans')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    input_summary = models.TextField(help_text="Summary of inputs used for generation")
    plan_text = models.TextField()
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rescue Plan for Incident #{self.incident_id} at {self.generated_at}"

    class Meta:
        ordering = ['-generated_at']
