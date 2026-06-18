from django.db import models
from core.models import CoreModel

class Doctor(CoreModel):
    name = models.CharField(max_length=255)
    specialization = models.CharField(max_length=255, db_index=True)
    contact_number = models.CharField(max_length=20, unique=True)
    email = models.EmailField(unique=True)

    def __str__(self):
        return f"{self.name} - {self.specialization}"

