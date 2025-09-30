from django.db import models
from django.conf import settings

class SystemTime(models.Model):
    singleton = models.BooleanField(default=True, unique=True, editable=False)

    is_active = models.BooleanField(default=False)
    simulated_now = models.DateTimeField(null=True, blank=True)
    timezone = models.CharField(max_length=64, default="UTC")

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="system_time_updates"
    )
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        state = "ON" if self.is_active else "OFF"
        return f"SystemTime({state}, {self.simulated_now})"

    class Meta:
        db_table = "system_time"