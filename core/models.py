"""
Reusable core base models for the application.
"""
import uuid
from django.db import models

class UUIDPrimaryKeyModel(models.Model):
    """
    Abstract base model that replaces the standard auto-incrementing integer ID
    with a globally unique UUIDv4 primary key.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class TimeStampedModel(models.Model):
    """
    Abstract base model that provides self-updating 'created_at' and 'updated_at' fields.
    """
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class CoreModel(UUIDPrimaryKeyModel, TimeStampedModel):
    """
    Combined abstract base model providing UUID primary keys and timestamp tracking.
    Recommended for standardizing models across the project.
    """
    class Meta:
        abstract = True
