import pytest
from django.contrib.auth import get_user_model
from users.serializers import RegisterSerializer, LoginSerializer

User = get_user_model()

@pytest.mark.django_db
class TestRegisterSerializer:

    def test_missing_required_fields(self):
        serializer = RegisterSerializer(data={})
        assert not serializer.is_valid()
        assert 'Email is required.' in serializer.errors['email']
        assert 'Password is required.' in serializer.errors['password']

    def test_blank_fields(self):
        serializer = RegisterSerializer(data={'email': '', 'password': ''})
        assert not serializer.is_valid()
        assert 'Email cannot be blank.' in serializer.errors['email']
        assert 'Password cannot be blank.' in serializer.errors['password']

    def test_malformed_email(self):
        serializer = RegisterSerializer(data={'email': 'not-an-email', 'password': 'StrongPassword1!'})
        assert not serializer.is_valid()
        assert 'Invalid email format.' in serializer.errors['email']

    def test_duplicate_email(self, mock_user):
        # mock_user creates an account with 'testuser@example.com'
        serializer = RegisterSerializer(data={'email': 'testuser@example.com', 'password': 'AnotherPassword1!'})
        assert not serializer.is_valid()
        assert 'A user with this email already exists.' in serializer.errors['email']

    def test_weak_password_length(self):
        serializer = RegisterSerializer(data={'email': 'new@example.com', 'password': 'Short1!'})
        assert not serializer.is_valid()
        assert 'Password must be at least 8 characters long.' in serializer.errors['password']

    def test_weak_password_no_number(self):
        serializer = RegisterSerializer(data={'email': 'new@example.com', 'password': 'NoNumberHere!'})
        assert not serializer.is_valid()
        assert 'Password must contain at least one number.' in serializer.errors['password']

    def test_weak_password_no_special(self):
        serializer = RegisterSerializer(data={'email': 'new@example.com', 'password': 'NoSpecialChar123'})
        assert not serializer.is_valid()
        assert 'Password must contain at least one special character.' in serializer.errors['password']

    def test_valid_registration(self):
        serializer = RegisterSerializer(data={'email': 'new@example.com', 'password': 'StrongPassword1!'})
        assert serializer.is_valid()


@pytest.mark.django_db
class TestLoginSerializer:

    def test_missing_required_fields(self):
        serializer = LoginSerializer(data={})
        assert not serializer.is_valid()
        assert 'Email is required.' in serializer.errors['email']
        assert 'Password is required.' in serializer.errors['password']

    def test_blank_fields(self):
        serializer = LoginSerializer(data={'email': '', 'password': ''})
        assert not serializer.is_valid()
        assert 'Email cannot be blank.' in serializer.errors['email']
        assert 'Password cannot be blank.' in serializer.errors['password']

    def test_malformed_email(self):
        serializer = LoginSerializer(data={'email': 'not-an-email', 'password': 'StrongPassword1!'})
        assert not serializer.is_valid()
        assert 'Invalid email format.' in serializer.errors['email']

    def test_invalid_credentials(self, mock_user):
        serializer = LoginSerializer(data={'email': 'testuser@example.com', 'password': 'WrongPassword1!'})
        assert not serializer.is_valid()
        # Invalid credentials throw a non_field_error natively, but we mapped it to 'detail' for consistency
        assert 'Invalid email or password.' in serializer.errors['detail']

    def test_valid_login(self, mock_user):
        serializer = LoginSerializer(data={'email': 'testuser@example.com', 'password': 'TestPassword123!'})
        assert serializer.is_valid()
