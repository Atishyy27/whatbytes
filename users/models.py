"""
Models for user management and authentication.

This module defines a custom User model replacing Django's default User,
using email as the primary identifier instead of a username.
"""
from typing import Optional, Any
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

class CustomUserManager(BaseUserManager):
    """
    Manager for the CustomUser model.
    Enforces email normalization and validation during user creation.
    """
    
    def create_user(self, email: str, password: Optional[str] = None, **extra_fields: Any) -> 'CustomUser':
        """
        Create and save a regular user with the given email and password.
        
        Args:
            email: The user's email address.
            password: The user's raw password.
            **extra_fields: Additional fields to set on the user model.
            
        Returns:
            The newly created CustomUser instance.
            
        Raises:
            ValueError: If the email is missing or malformed.
        """
        if not email or not str(email).strip():
            raise ValueError(_('The Email must be set'))
            
        email = self.normalize_email(email).strip().lower()
        
        try:
            validate_email(email)
        except ValidationError:
            raise ValueError(_('Invalid email format'))
            
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: Optional[str] = None, **extra_fields: Any) -> 'CustomUser':
        """
        Create and save a superuser with the given email and password.
        
        Args:
            email: The superuser's email address.
            password: The superuser's raw password.
            **extra_fields: Additional fields to set on the user model.
            
        Returns:
            The newly created CustomUser instance.
            
        Raises:
            ValueError: If is_staff or is_superuser are not True.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model where the email address uniquely identifies users.
    """
    email = models.EmailField(_('email address'), unique=True, db_index=True)
    
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        constraints = [
            models.UniqueConstraint(
                Lower('email'),
                name='unique_lower_email'
            )
        ]

    def __str__(self) -> str:
        """Return the string representation of the user."""
        return str(self.email)
