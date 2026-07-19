from django.db import models

class WeatherCache(models.Model):
    latitude = models.FloatField()
    longitude = models.FloatField()
    data = models.JSONField()
    fetched_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Weather at ({self.latitude:.2f}, {self.longitude:.2f}) - {self.fetched_at}"

    class Meta:
        unique_together = ['latitude', 'longitude']

class WeatherAlertThreshold(models.Model):
    COMPARISON_CHOICES = [
        ('gt', 'Greater Than'),
        ('gte', 'Greater Than or Equal'),
        ('lt', 'Less Than'),
        ('lte', 'Less Than or Equal'),
    ]
    parameter = models.CharField(max_length=50, help_text="e.g., wind_speed, rain_probability, temperature")
    threshold_value = models.FloatField()
    comparison = models.CharField(max_length=5, choices=COMPARISON_CHOICES)
    alert_message_template = models.TextField(help_text="Use {value} and {parameter} as placeholders.")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.parameter} {self.comparison} {self.threshold_value}"

    def check_crossed(self, value):
        if self.comparison == 'gt':
            return value > self.threshold_value
        elif self.comparison == 'gte':
            return value >= self.threshold_value
        elif self.comparison == 'lt':
            return value < self.threshold_value
        elif self.comparison == 'lte':
            return value <= self.threshold_value
        return False
