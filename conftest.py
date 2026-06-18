import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

@pytest.fixture
def mock_user(db):
    """
    Creates a mock user in the database.
    Injecting the 'db' fixture enables database access for this fixture.
    """
    return User.objects.create_user(
        email='testuser@example.com',
        password='TestPassword123!'
    )

@pytest.fixture
def unauthenticated_client():
    """
    Returns an unauthenticated APIClient.
    """
    return APIClient()

@pytest.fixture
def authenticated_client(mock_user):
    """
    Returns an APIClient authenticated with a JWT for the mock_user.
    """
    client = APIClient()
    refresh = RefreshToken.for_user(mock_user)
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return client
