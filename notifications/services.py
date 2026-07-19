import logging
from django.conf import settings
from .models import AlertLog, Notification

logger = logging.getLogger(__name__)

class NotificationService:
    def send(self, recipient, subject, message, channel='console'):
        raise NotImplementedError

    def send_in_app(self, user, title, message, link=''):
        Notification.objects.create(
            user=user,
            title=title,
            message=message,
            link=link
        )
        AlertLog.objects.create(
            recipient=user,
            channel='in_app',
            subject=title,
            message=message
        )

class ConsoleNotificationAdapter(NotificationService):
    def send(self, recipient, subject, message, channel='console'):
        # Log to db
        AlertLog.objects.create(
            recipient=recipient,
            channel=channel,
            subject=subject,
            message=message
        )
        
        # Simulated SMS print
        phone = getattr(recipient.profile, 'phone', 'N/A')
        print(f"\n==========================================")
        print(f"[SIMULATED SMS] To: {recipient.username} ({phone})")
        print(f"Subject: {subject}")
        print(f"Message: {message}")
        print(f"==========================================\n")
        
        # Also create in-app notification
        self.send_in_app(recipient, subject, message)

class TwilioAdapter(NotificationService):
    def send(self, recipient, subject, message, channel='sms'):
        phone = getattr(recipient.profile, 'phone', None)
        if not phone:
            logger.warning(f"Cannot send Twilio SMS to {recipient.username}: no phone number")
            return

        AlertLog.objects.create(
            recipient=recipient,
            channel='sms',
            subject=subject,
            message=message
        )
        
        try:
            from twilio.rest import Client
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            sms = client.messages.create(
                body=f"{subject}: {message}",
                from_=settings.TWILIO_PHONE_NUMBER,
                to=phone,
            )
            logger.info(f"Twilio SMS sent successfully: {sms.sid}")
            print(f"[TWILIO DISPATCH SUCCESS] Sid: {sms.sid} to {phone}")
        except Exception as e:
            logger.error(f"Twilio SMS dispatch failed: {str(e)}")
            print(f"[TWILIO DISPATCH FAILED] Error: {str(e)}")
            
        self.send_in_app(recipient, subject, message)

class Fast2SMSAdapter(NotificationService):
    def send(self, recipient, subject, message, channel='sms'):
        phone = getattr(recipient.profile, 'phone', None)
        if not phone:
            logger.warning(f"Cannot send Fast2SMS to {recipient.username}: no phone number")
            return

        AlertLog.objects.create(
            recipient=recipient,
            channel='sms',
            subject=subject,
            message=message
        )
        
        # FAST2SMS DISPATCH CODE STUB
        # import requests
        # url = "https://www.fast2sms.com/dev/bulkV2"
        # payload = {
        #     "route": "q",
        #     "message": f"{subject}: {message}",
        #     "language": "english",
        #     "flash": 0,
        #     "numbers": phone,
        # }
        # headers = {
        #     "authorization": settings.FAST2SMS_API_KEY,
        #     "Content-Type": "application/json",
        # }
        # requests.post(url, json=payload, headers=headers)
        
        print(f"[FAST2SMS ADAPTER STUB] Dispatched SMS to {phone}: {subject} - {message}")
        self.send_in_app(recipient, subject, message)

def get_notification_service():
    """
    Returns TwilioAdapter or Fast2SMSAdapter if credentials configured, otherwise ConsoleNotificationAdapter.
    """
    if getattr(settings, 'TWILIO_ACCOUNT_SID', '') and getattr(settings, 'TWILIO_AUTH_TOKEN', ''):
        return TwilioAdapter()
    if getattr(settings, 'FAST2SMS_API_KEY', ''):
        return Fast2SMSAdapter()
    return ConsoleNotificationAdapter()
