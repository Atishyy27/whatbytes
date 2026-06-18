import pytest
from django.urls import path, reverse
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.test import APIClient
from rest_framework.exceptions import ValidationError, AuthenticationFailed, PermissionDenied

class ExceptionTestView(APIView):
    """
    Dummy view strictly for throwing various exceptions to test the global exception handler.
    """
    def get(self, request, *args, **kwargs):
        exc_type = request.query_params.get('type')
        if exc_type == 'validation':
            raise ValidationError({"field": ["This field is bad."]})
        elif exc_type == 'auth':
            raise AuthenticationFailed("Invalid token.")
        elif exc_type == 'permission':
            raise PermissionDenied("You do not have permission.")
        elif exc_type == 'server':
            raise ValueError("Something exploded!")
        elif exc_type == 'integrity':
            from django.db import IntegrityError
            raise IntegrityError("UNIQUE constraint failed")
        return Response({"success": True})

urlpatterns = [
    path('test-exceptions/', ExceptionTestView.as_view(), name='test_exceptions'),
]

@pytest.mark.urls(__name__)
class TestGlobalExceptionHandler:
    def setup_method(self):
        self.client = APIClient()
        self.url = reverse('test_exceptions')

    def test_validation_error_format(self):
        response = self.client.get(f"{self.url}?type=validation")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert response.data['message'] == "Validation Error"
        assert response.data['errors']['field'] == ["This field is bad."]

    def test_authentication_error_format(self):
        response = self.client.get(f"{self.url}?type=auth")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data['success'] is False
        assert response.data['message'] == "Authentication Failed"
        assert response.data['errors']['detail'] == "Invalid token."

    def test_permission_error_format(self):
        response = self.client.get(f"{self.url}?type=permission")
        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.data['success'] is False
        assert response.data['message'] == "Permission Denied"
        assert response.data['errors']['detail'] == "You do not have permission."

    def test_unexpected_server_error_format(self):
        response = self.client.get(f"{self.url}?type=server")
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.data['success'] is False
        assert response.data['message'] == "An unexpected server error occurred."
        assert response.data['errors']['detail'] == "Something exploded!"

    def test_integrity_error_format(self):
        response = self.client.get(f"{self.url}?type=integrity")
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert response.data['message'] == "Database Integrity Error"
        assert response.data['errors']['detail'] == "A record with these details already exists or violates a constraint."
