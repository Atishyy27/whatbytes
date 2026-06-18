"""
API views for handling authentication workflows.
"""
import logging
from typing import Any

from rest_framework import generics, status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenRefreshView as BaseTokenRefreshView

from .serializers import RegisterSerializer, LoginSerializer
from .services import auth_service

logger = logging.getLogger('users.auth')

class RegisterView(generics.GenericAPIView):
    """
    API endpoint for registering a new user account.
    """
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Handle POST requests for user registration."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = auth_service.create_user(
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password']
        )
        
        logger.info(
            "User registered successfully", 
            extra={"extra_info": {"event": "user_registered", "email": user.email}}
        )
        
        return Response({
            "success": True,
            "message": "User registered successfully.",
            "data": {
                "user": {"email": user.email}
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(generics.GenericAPIView):
    """
    API endpoint for logging in a user and issuing JWT tokens.
    """
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer

    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Handle POST requests for user login."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = serializer.validated_data['user']
        tokens = auth_service.generate_tokens_for_user(user)
        
        logger.info(
            "User login successful", 
            extra={"extra_info": {"event": "user_login_success", "email": user.email}}
        )
        
        return Response({
            "success": True,
            "message": "Login successful.",
            "data": tokens
        }, status=status.HTTP_200_OK)


class CustomTokenRefreshView(BaseTokenRefreshView):
    """
    API endpoint for refreshing an expired access token using a valid refresh token.
    Extends SimpleJWT's view to strictly match the consistent JSON response schema.
    """
    def post(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """Handle POST requests for token refresh."""
        response = super().post(request, *args, **kwargs)
        
        if response.status_code == status.HTTP_200_OK:
            logger.info(
                "Token refreshed successfully", 
                extra={"extra_info": {"event": "token_refresh_success"}}
            )
            formatted_data = {
                "success": True,
                "message": "Token refreshed successfully.",
                "data": response.data
            }
            response.data = formatted_data
            
        return response
