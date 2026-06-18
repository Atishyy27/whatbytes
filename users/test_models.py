import pytest
from django.contrib.auth import get_user_model
from django.db.utils import IntegrityError
from django.core.exceptions import ValidationError

User = get_user_model()

@pytest.mark.django_db
class TestCustomUserModel:

    def test_create_user_success(self):
        email = 'normal@user.com'
        user = User.objects.create_user(email=email, password='foo')
        assert user.email == email

    def test_create_user_missing_email(self):
        with pytest.raises(ValueError, match='The Email must be set'):
            User.objects.create_user(email=None, password='foo')
            
    def test_create_user_empty_email(self):
        with pytest.raises(ValueError, match='The Email must be set'):
            User.objects.create_user(email='   ', password='foo')

    def test_invalid_email_format(self):
        with pytest.raises(ValueError, match='Invalid email format'):
            User.objects.create_user(email='not-an-email', password='foo')

    def test_email_normalization(self):
        """Test that email is lowercased and spaces are trimmed."""
        email = '   Test@ExAmple.COM  '
        user = User.objects.create_user(email=email, password='foo')
        assert user.email == 'test@example.com'

    def test_create_user_duplicate_email(self):
        email = 'duplicate@user.com'
        User.objects.create_user(email=email, password='foo')
        
        with pytest.raises(IntegrityError):
            User.objects.create_user(email=email, password='bar')

    def test_db_level_case_insensitive_uniqueness(self):
        email1 = 'unique@user.com'
        email2 = 'UNIQUE@user.com'
        User.objects.create_user(email=email1, password='foo')
        
        # Test db-level constraint by bypassing the manager normalization
        with pytest.raises(IntegrityError):
            User.objects.create(email=email2, password='bar')

    def test_create_superuser_success(self):
        email = 'super@user.com'
        admin_user = User.objects.create_superuser(email=email, password='foo')
        assert admin_user.is_staff is True
        assert admin_user.is_superuser is True
