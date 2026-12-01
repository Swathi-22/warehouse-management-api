from django.db import models

class Location(models.Model):
    class Kind(models.TextChoices):
        TRANSFER = "TRANSFER", "Transfer point"
        STORAGE = "STORAGE", "Storage"

    code = models.CharField(max_length=2, unique=True)
    kind = models.CharField(max_length=12, choices=Kind.choices)
    def __str__(self):
        return self.code
