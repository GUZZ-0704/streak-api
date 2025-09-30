from django.db import models
from django.conf import settings

class LoginEvent(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="login_events"
    )

    login_on = models.DateField()
    created_at = models.DateTimeField(auto_now=False, auto_now_add=True)

    def __str__(self):
        return f"Login {self.user_id} @ {self.login_on}"

    class Meta:
        db_table = "login_event"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "login_on"]),
        ]
        unique_together = [("user", "login_on")]