"""
Authentication serializers for user registration and login.
"""
import re
import logging
from typing import Dict, Any

from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from django.contrib.auth import get_user_model, authenticate

logger = logging.getLogger('users.auth')
User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for registering new users.
    Enforces strong password policies and unique email constraints.
    """
    email = serializers.EmailField(
        required=True,
        validators=[UniqueValidator(queryset=User.objects.all(), message='A user with this email already exists.')],
        error_messages={
            'required': 'Email is required.',
            'blank': 'Email cannot be blank.',
            'invalid': 'Invalid email format.',
        }
    )
    password = serializers.CharField(
        write_only=True, 
        required=True, 
        style={'input_type': 'password'},
        error_messages={
            'required': 'Password is required.',
            'blank': 'Password cannot be blank.',
        }
    )

    class Meta:
        model = User
        fields = ('email', 'password')
        extra_kwargs = {
            'email': {
                'error_messages': {
                    'unique': 'A user with this email already exists.'
                }
            }
        }

    def validate_password(self, value: str) -> str:
        """
        Validate that the password meets complexity requirements:
        - Minimum 8 characters
        - Contains at least one number
        - Contains at least one special character
        """
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long.")
        if not re.search(r'\d', value):
            raise serializers.ValidationError("Password must contain at least one number.")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>\-_\+=/]', value):
            raise serializers.ValidationError("Password must contain at least one special character.")
        return value


class LoginSerializer(serializers.Serializer):
    """
    Serializer for authenticating users.
    Validates credentials against the database and ensures the account is active.
    """
    email = serializers.EmailField(
        required=True,
        error_messages={
            'required': 'Email is required.',
            'blank': 'Email cannot be blank.',
            'invalid': 'Invalid email format.',
        }
    )
    password = serializers.CharField(
        write_only=True, 
        required=True,
        style={'input_type': 'password'},
        error_messages={
            'required': 'Password is required.',
            'blank': 'Password cannot be blank.',
        }
    )

    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Authenticate the user credentials and inject the user object into validated data.
        """
        email = data.get('email')
        password = data.get('password')

        if email and password:
            user = authenticate(request=self.context.get('request'), email=email, password=password)
            
            if not user:
                logger.warning(
                    "User login failed: invalid credentials", 
                    extra={"extra_info": {"event": "user_login_failed", "email": email}}
                )
                raise serializers.ValidationError({"detail": "Invalid email or password."})
                
            if not user.is_active:
                logger.warning(
                    "User login failed: account disabled", 
                    extra={"extra_info": {"event": "user_login_failed_disabled", "email": email}}
                )
                raise serializers.ValidationError({"detail": "User account is disabled."})
        
        data['user'] = user
        return data
