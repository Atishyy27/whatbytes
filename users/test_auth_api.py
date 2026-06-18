import pytest
from django.urls import reverse
from rest_framework import status

@pytest.mark.django_db
class TestAuthAPI:

    def test_register_success(self, unauthenticated_client):
        """Test successful registration returns correct API format."""
        url = reverse('auth_register')
        data = {
            'email': 'newuser@example.com',
            'password': 'StrongPassword1!'
        }
        response = unauthenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['success'] is True
        assert 'data' in response.data
        assert response.data['data']['user']['email'] == 'newuser@example.com'

    def test_register_weak_password(self, unauthenticated_client):
        """Test registration fails and returns standard error format."""
        url = reverse('auth_register')
        data = {
            'email': 'weakuser@example.com',
            'password': 'weak'
        }
        response = unauthenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert 'errors' in response.data
        assert 'password' in response.data['errors']

    def test_login_success(self, unauthenticated_client, mock_user):
        """Test successful login returns access and refresh tokens in data."""
        url = reverse('auth_login')
        data = {
            'email': 'testuser@example.com',
            'password': 'TestPassword123!'
        }
        response = unauthenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['success'] is True
        assert 'access' in response.data['data']
        assert 'refresh' in response.data['data']

    def test_login_wrong_password(self, unauthenticated_client, mock_user):
        """Test login fails and returns formatted errors."""
        url = reverse('auth_login')
        data = {
            'email': 'testuser@example.com',
            'password': 'WrongPassword123!'
        }
        response = unauthenticated_client.post(url, data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert 'errors' in response.data
        assert 'detail' in response.data['errors']
