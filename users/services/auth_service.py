"""
Authentication business logic service.
Separates core authentication processes from HTTP request parsing.
"""
from typing import Dict
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

def create_user(email: str, password: str) -> 'CustomUser':
    """
    Handle the business logic for creating a new user.
    
    Args:
        email: The validated user email address.
        password: The validated raw password.
        
    Returns:
        The newly created CustomUser object.
    """
    return User.objects.create_user(email=email, password=password)


def generate_tokens_for_user(user: 'CustomUser') -> Dict[str, str]:
    """
    Generate JWT access and refresh tokens for a given user.
    
    Args:
        user: The authenticated CustomUser object.
        
    Returns:
        A dictionary containing the stringified 'access' and 'refresh' tokens.
    """
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }
