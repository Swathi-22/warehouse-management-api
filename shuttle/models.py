from django.db import models
class Shuttle(models.Model):
    shuttle_id = models.CharField(max_length=30, unique=True)
    status = models.CharField(max_length=30, default="AVAILABLE")
    battery_percentage = models.PositiveSmallIntegerField(default=100)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return self.shuttle_id
