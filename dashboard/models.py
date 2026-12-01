from django.db import models
class DailyWarehouseHistory(models.Model):
    date = models.DateField(unique=True)
    occupied_count = models.PositiveSmallIntegerField()
    free_count = models.PositiveSmallIntegerField()
    is_sample = models.BooleanField(default=True)
    class Meta:
        ordering = ["date"]
    def __str__(self):
        return str(self.date)
