import pytest
from django.db import IntegrityError, transaction
from django.contrib.auth import get_user_model
from patients.models import Patient, PatientDoctorMapping
from doctors.models import Doctor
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
            owner_id=None  # Invalid ID or None if null=False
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

@pytest.mark.django_db
def test_patient_doctor_mapping_unique_constraint(mock_user):
    """Test that a patient and doctor mapping is unique to prevent race conditions."""
    patient = Patient.objects.create(
        name="John Mapping",
        date_of_birth=datetime.date(1990, 1, 1),
        gender="M",
        contact_number="+1234567890",
        owner=mock_user
    )
    doctor = Doctor.objects.create(
        name="Dr. Smith",
        specialization="Cardiology",
        contact_number="+0987654321",
        email="smith@example.com"
    )
    
    # Create the first mapping
    PatientDoctorMapping.objects.create(patient=patient, doctor=doctor)
    
    # Try to create the exact same mapping again
    with pytest.raises(IntegrityError):
        PatientDoctorMapping.objects.create(patient=patient, doctor=doctor)

@pytest.mark.django_db
def test_mapping_cascade_delete_on_doctor(mock_user):
    """Test that deleting a Doctor cascades and deletes the Mapping."""
    patient = Patient.objects.create(
        name="Cascade Patient",
        date_of_birth=datetime.date(1990, 1, 1),
        gender="M",
        contact_number="+1234567890",
        owner=mock_user
    )
    doctor = Doctor.objects.create(
        name="Dr. Cascade",
        specialization="Cardiology",
        contact_number="+0987654321",
        email="cascade@example.com"
    )
    mapping = PatientDoctorMapping.objects.create(patient=patient, doctor=doctor)
    assert PatientDoctorMapping.objects.filter(id=mapping.id).exists()
    
    doctor.delete()
    
    assert not PatientDoctorMapping.objects.filter(id=mapping.id).exists()

@pytest.mark.django_db
def test_mapping_cascade_delete_on_patient(mock_user):
    """Test that deleting a Patient cascades and deletes the Mapping."""
    patient = Patient.objects.create(
        name="Cascade Patient 2",
        date_of_birth=datetime.date(1990, 1, 1),
        gender="M",
        contact_number="+1234567890",
        owner=mock_user
    )
    doctor = Doctor.objects.create(
        name="Dr. Cascade 2",
        specialization="Cardiology",
        contact_number="+0987654322",
        email="cascade2@example.com"
    )
    mapping = PatientDoctorMapping.objects.create(patient=patient, doctor=doctor)
    assert PatientDoctorMapping.objects.filter(id=mapping.id).exists()
    
    patient.delete()
    
    assert not PatientDoctorMapping.objects.filter(id=mapping.id).exists()
