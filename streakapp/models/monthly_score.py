from django.db import models
from django.conf import settings

class MonthlyScore(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="monthly_scores"
    )
    year = models.PositiveIntegerField()
    month = models.PositiveSmallIntegerField()
    points = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user_id} {self.year}-{self.month:02d}: {self.points}"

    class Meta:
        db_table = "monthly_score"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "year", "month"], name="uniq_user_year_month"
            ),
            models.CheckConstraint(check=models.Q(month__gte=1, month__lte=12), name="month_between_1_and_12"),
        ]
        indexes = [
            models.Index(fields=["year", "month"]),
            models.Index(fields=["-points"]),
        ]