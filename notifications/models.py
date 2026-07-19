from django.db import models
from django.contrib.auth.models import User

class AlertLog(models.Model):
    CHANNEL_CHOICES = [
        ('console', 'Console'),
        ('sms', 'SMS'),
        ('in_app', 'In-App'),
        ('email', 'Email'),
    ]
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='alert_logs')
    channel = models.CharField(max_length=10, choices=CHANNEL_CHOICES, default='console')
    subject = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.channel}] {self.subject} -> {self.recipient.username}"

    class Meta:
        ordering = ['-sent_at']

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=300, blank=True, help_text='Redirect URL click destination')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} -> {self.user.username}"

    class Meta:
        ordering = ['-created_at']
