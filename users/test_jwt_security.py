import pytest
from datetime import timedelta
from django.urls import path, reverse
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from users.views import CustomTokenRefreshView

class DummyProtectedView(APIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response({"message": "You are in!"})

# Setup local urlconf for these tests to provide a dummy protected endpoint
urlpatterns = [
    path('dummy-protected/', DummyProtectedView.as_view(), name='dummy_protected'),
    path('auth/refresh/', CustomTokenRefreshView.as_view(), name='token_refresh_test'),
]

@pytest.mark.django_db
@pytest.mark.urls(__name__)
class TestJWTSecurity:
    def test_expired_token_returns_401(self, mock_user):
        """Test accessing a protected endpoint with an expired JWT returns 401."""
        client = APIClient()
        
        # Generate an access token and artificially expire it
        access = AccessToken.for_user(mock_user)
        access.set_exp(lifetime=timedelta(days=-1))
        
        client.credentials(HTTP_AUTHORIZATION=f'Bearer {access}')
        
        url = reverse('dummy_protected')
        response = client.get(url)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data['success'] is False
        assert response.data['errors']['code'] == 'token_not_valid'

    def test_refreshing_blacklisted_token_fails(self, mock_user, unauthenticated_client):
        """Test that attempting to refresh a blacklisted refresh token fails."""
        refresh = RefreshToken.for_user(mock_user)
        
        # Blacklist the token explicitly
        refresh.blacklist()
        
        url = reverse('token_refresh_test')
        data = {
            'refresh': str(refresh)
        }
        
        response = unauthenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data['success'] is False
        assert response.data['errors']['code'] == 'token_not_valid'
