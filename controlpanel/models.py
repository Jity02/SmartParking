from django.db import models
from parking.models import ParkingStatus


class SlotControl(models.Model):
    slot = models.OneToOneField(
        ParkingStatus,
        on_delete=models.CASCADE,
        related_name="control"
    )

    is_locked = models.BooleanField(default=False)
    is_manual_override = models.BooleanField(default=False)
    maintenance_mode = models.BooleanField(default=False)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Control for {self.slot.slot}"
    

from django.contrib.auth.models import User


class AdminActionLog(models.Model):

    ACTION_TYPES = [
        ("status_toggle", "Status Toggled"),
        ("lock_toggle", "Lock Toggled"),
        ("maintenance_toggle", "Maintenance Toggled"),
        ("override_toggle", "Override Toggled"),
    ]

    admin = models.ForeignKey(User, on_delete=models.CASCADE)
    slot = models.ForeignKey(ParkingStatus, on_delete=models.CASCADE)
    action_type = models.CharField(max_length=50, choices=ACTION_TYPES)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.admin.username} - {self.action_type} - {self.slot.slot}"