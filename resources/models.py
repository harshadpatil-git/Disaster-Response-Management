from django.db import models
from django.contrib.auth.models import User
from incidents.models import Incident

class ResourceInventory(models.Model):
    RESOURCE_TYPES = [
        ('food_packets', 'Food Packets'),
        ('medical_kits', 'Medical Kits'),
        ('shelter_capacity', 'Shelter Capacity'),
        ('blankets', 'Blankets'),
        ('water_bottles', 'Water Bottles'),
        ('tarpaulins', 'Tarpaulins'),
        ('first_aid', 'First Aid Kits'),
    ]
    ngo = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resource_inventories')
    resource_type = models.CharField(max_length=30, choices=RESOURCE_TYPES)
    quantity = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=10)
    last_updated = models.DateTimeField(auto_now=True)

    @property
    def is_low_stock(self):
        return self.quantity <= self.low_stock_threshold

    def __str__(self):
        return f"{self.get_resource_type_display()} - {self.quantity} units ({self.ngo.username})"

    class Meta:
        unique_together = ['ngo', 'resource_type']
        ordering = ['resource_type']

class ResourceDispatch(models.Model):
    inventory = models.ForeignKey(ResourceInventory, on_delete=models.CASCADE, related_name='dispatches')
    incident = models.ForeignKey(Incident, on_delete=models.CASCADE, related_name='resource_dispatches')
    quantity_dispatched = models.PositiveIntegerField()
    dispatched_at = models.DateTimeField(auto_now_add=True)
    dispatched_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.quantity_dispatched}x {self.inventory.get_resource_type_display()} -> Incident #{self.incident_id}"

    class Meta:
        ordering = ['-dispatched_at']
