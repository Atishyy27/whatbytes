import pytest
from django.db import IntegrityError
from django.contrib.auth import get_user_model
from patients.models import Patient
import datetime

User = get_user_model()

@pytest.mark.django_db
def test_patient_model_creation(mock_user):
    """Test standard Patient creation."""
    patient = Patient.objects.create(
        name="John Doe",
        date_of_birth=datetime.date(1990, 1, 1),
        gender="M",
        contact_number="+1234567890",
        owner=mock_user
    )
    assert patient.id is not None
    assert patient.owner == mock_user

@pytest.mark.django_db
def test_patient_foreign_key_constraint():
    """Verify that a Patient cannot be created without a valid owner (ForeignKey constraint)."""
    with pytest.raises(IntegrityError):
        Patient.objects.create(
            name="No Owner",
            date_of_birth=datetime.date(1995, 5, 5),
            gender="F",
            contact_number="+0987654321",
            owner_id=9999  # Invalid ID or None if null=False
        )

@pytest.mark.django_db
def test_patient_cascade_delete(mock_user):
    """Verify that deleting a User cascades to delete their associated Patients."""
    patient = Patient.objects.create(
        name="Jane Doe",
        date_of_birth=datetime.date(1985, 2, 2),
        gender="F",
        contact_number="+1122334455",
        owner=mock_user
    )
    
    # Ensure patient exists
    assert Patient.objects.filter(id=patient.id).exists()
    
    # Delete the user
    mock_user.delete()
    
    # Ensure patient is cascade deleted
    assert not Patient.objects.filter(id=patient.id).exists()
