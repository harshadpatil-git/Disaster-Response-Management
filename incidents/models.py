from django.db import models
from django.contrib.auth.models import User

class Incident(models.Model):
    CATEGORY_CHOICES = [
        ('flood', 'Flood'),
        ('fire', 'Fire'),
        ('earthquake', 'Earthquake'),
        ('medical', 'Medical Emergency'),
        ('building_collapse', 'Building Collapse'),
        ('cyclone', 'Cyclone / High Wind'),
        ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('en_route', 'En Route'),
        ('on_site', 'On Site'),
        ('resolved', 'Resolved'),
    ]
    reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_incidents')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(help_text='Describe the emergency situation in detail')
    people_affected = models.PositiveIntegerField(default=1)
    latitude = models.FloatField()
    longitude = models.FloatField()
    address = models.CharField(max_length=300, blank=True, help_text='Approximate address or landmark')
    photo = models.ImageField(upload_to='incident_photos/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority_score = models.FloatField(default=0.0)
    assigned_volunteers = models.ManyToManyField(User, related_name='assigned_incidents', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"[{self.get_category_display()}] {self.description[:30]}... (#{self.pk})"

    @property
    def priority_level(self):
        if self.priority_score >= 70:
            return 'high'
        elif self.priority_score >= 40:
            return 'medium'
        return 'low'

    @property
    def response_time_hours(self):
        if self.resolved_at:
            delta = self.resolved_at - self.created_at
            return round(delta.total_seconds() / 3600, 1)
        return None

    class Meta:
        ordering = ['-priority_score', '-created_at']

class IncidentTimeline(models.Model):
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='timeline_entries')
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=100)  # e.g., 'Incident Reported', 'Status Changed', 'Volunteer Assigned'
    details = models.TextField(blank=True)
    old_value = models.CharField(max_length=50, blank=True)
    new_value = models.CharField(max_length=50, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} on Incident #{self.incident_id} at {self.timestamp}"

    class Meta:
        ordering = ['-timestamp']
