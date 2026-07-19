from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import Profile
from weather.services import fetch_weather, check_danger_thresholds
from notifications.services import get_notification_service

class Command(BaseCommand):
    help = (
        "Scheduled background task. Iterates through users opted in to weather alerts, "
        "checks their home location against active thresholds, and dispatches SMS/notifications."
    )

    def handle(self, *args, **options):
        # Fetch citizens opted in to SMS and having mapped coordinates
        profiles = Profile.objects.filter(
            sms_opt_in=True,
            home_latitude__isnull=False,
            home_longitude__isnull=False
        ).select_related('user')
        
        self.stdout.write(f"Scanning weather forecast metrics for {profiles.count()} citizens...")
        
        notification_service = get_notification_service()
        alerts_sent = 0
        
        for profile in profiles:
            try:
                weather_data = fetch_weather(profile.home_latitude, profile.home_longitude)
                if not weather_data:
                    self.stdout.write(self.style.WARNING(f"Weather data unavailable for user {profile.user.username}"))
                    continue
                    
                triggered = check_danger_thresholds(weather_data)
                
                for alert in triggered:
                    subject = "🌪️ Relief-Care Severe Weather Alert"
                    msg = (
                        f"Attention {profile.user.first_name or profile.user.username}! "
                        f"Severe forecast detected near your registered home area. "
                        f"{alert['message']}. Please stay safe and secure loose outdoor items."
                    )
                    
                    # Dispatch notification/SMS
                    notification_service.send(
                        recipient=profile.user,
                        subject=subject,
                        message=msg,
                        channel='sms'
                    )
                    alerts_sent += 1
                    
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Failed to scan weather alerts for {profile.user.username}: {str(e)}"))
                
        self.stdout.write(self.style.SUCCESS(f"Finished weather scanner task. Dispatched {alerts_sent} severe weather alerts."))
