import pytest
from django.urls import reverse
from rest_framework import status
from django.contrib.auth import get_user_model
from patients.models import Patient, PatientDoctorMapping
from doctors.models import Doctor
import concurrent.futures

User = get_user_model()

@pytest.fixture
def other_user(db):
    return User.objects.create_user(
        email='otheruser@example.com',
        password='OtherPassword123!'
    )

@pytest.mark.django_db
class TestPatientAPI:
    def setup_method(self):
        # The router uses 'patient' as basename
        self.list_url = reverse('patient-list')

    def test_create_patient(self, authenticated_client, mock_user):
        """Test POST creation of a Patient."""
        data = {
            "name": "API Patient",
            "date_of_birth": "1992-02-02",
            "gender": "M",
            "contact_number": "+19876543210"
        }
        response = authenticated_client.post(self.list_url, data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert Patient.objects.count() == 1
        patient = Patient.objects.first()
        assert patient.name == "API Patient"
        assert patient.owner == mock_user  # Enforced to be auto-populated correctly

    def test_list_patients(self, authenticated_client, mock_user, other_user):
        """Test GET list, ensuring it only returns the user's patients with strict isolation."""
        my_patient_1 = Patient.objects.create(
            name="My Patient 1", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000000", owner=mock_user
        )
        my_patient_2 = Patient.objects.create(
            name="My Patient 2", date_of_birth="1980-01-02", 
            gender="F", contact_number="+10000000000", owner=mock_user
        )
        other_patient = Patient.objects.create(
            name="Other Patient", date_of_birth="1980-01-01", 
            gender="O", contact_number="+10000000001", owner=other_user
        )

        response = authenticated_client.get(self.list_url)
        assert response.status_code == status.HTTP_200_OK
        
        results = response.data.get('results', response.data) if isinstance(response.data, dict) else response.data
        
        # Verify response count
        assert len(results) == 2
        
        # Verify patient IDs and strict lack of cross-tenant leakage
        returned_ids = [str(r['id']) for r in results]
        assert str(my_patient_1.id) in returned_ids
        assert str(my_patient_2.id) in returned_ids
        assert str(other_patient.id) not in returned_ids
        
        # Verify ownership mapping
        for r in results:
            assert r['owner'] == mock_user.id

    def test_retrieve_patient(self, authenticated_client, mock_user):
        """Test GET detail of a Patient."""
        patient = Patient.objects.create(
            name="My Patient", date_of_birth="1980-01-01", 
            gender="O", contact_number="+10000000000", owner=mock_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        response = authenticated_client.get(detail_url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == "My Patient"

    def test_retrieve_patient_unauthorized(self, authenticated_client, other_user):
        """Test that a user cannot retrieve another user's patient."""
        patient = Patient.objects.create(
            name="Other Patient", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000001", owner=other_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        response = authenticated_client.get(detail_url)
        # Because we filter get_queryset() tightly, it will 404 instead of 403
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_patient(self, authenticated_client, mock_user):
        """Test PUT update of a Patient."""
        patient = Patient.objects.create(
            name="Old Name", date_of_birth="1980-01-01", 
            gender="O", contact_number="+10000000000", owner=mock_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        data = {
            "name": "New Name",
            "date_of_birth": "1980-01-01",
            "gender": "O",
            "contact_number": "+10000000000"
        }
        response = authenticated_client.put(detail_url, data, format='json')
        assert response.status_code == status.HTTP_200_OK
        
        patient.refresh_from_db()
        assert patient.name == "New Name"

    def test_delete_patient(self, authenticated_client, mock_user):
        """Test DELETE of a Patient."""
        patient = Patient.objects.create(
            name="To Be Deleted", date_of_birth="1980-01-01", 
            gender="O", contact_number="+10000000000", owner=mock_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        response = authenticated_client.delete(detail_url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Patient.objects.count() == 0

    def test_update_patient_unauthorized(self, authenticated_client, other_user):
        """Test that a user cannot PUT/update another user's patient."""
        patient = Patient.objects.create(
            name="Other Patient", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000001", owner=other_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        data = {
            "name": "Hacked Name",
            "date_of_birth": "1980-01-01",
            "gender": "M",
            "contact_number": "+10000000001"
        }
        response = authenticated_client.put(detail_url, data, format='json')
        # Should be 404 because get_queryset hides it completely
        assert response.status_code == status.HTTP_404_NOT_FOUND
        
        patient.refresh_from_db()
        assert patient.name == "Other Patient"

    def test_delete_patient_unauthorized(self, authenticated_client, other_user):
        """Test that a user cannot DELETE another user's patient."""
        patient = Patient.objects.create(
            name="Other Patient", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000001", owner=other_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        response = authenticated_client.delete(detail_url)
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert Patient.objects.filter(id=patient.id).exists()

    def test_invalid_phone_number_format(self, authenticated_client):
        """Test that invalid phone numbers are rejected with 400 Bad Request."""
        data = {
            "name": "API Patient",
            "date_of_birth": "1992-02-02",
            "gender": "M",
            "contact_number": "invalid-phone"
        }
        response = authenticated_client.post(self.list_url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "contact_number" in response.data['errors']

    def test_future_date_of_birth(self, authenticated_client):
        """Test that a future date of birth is rejected with 400 Bad Request."""
        import datetime
        future_date = (datetime.date.today() + datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        data = {
            "name": "API Patient",
            "date_of_birth": future_date,
            "gender": "M",
            "contact_number": "+19876543210"
        }
        response = authenticated_client.post(self.list_url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "date_of_birth" in response.data['errors']

    def test_missing_required_fields(self, authenticated_client):
        """Test that missing required fields result in 400 Bad Request."""
        data = {
            "name": "API Patient"
            # Missing date_of_birth, gender, contact_number
        }
        response = authenticated_client.post(self.list_url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "date_of_birth" in response.data['errors']
        assert "gender" in response.data['errors']
        assert "contact_number" in response.data['errors']

    def test_invalid_gender_rejected(self, authenticated_client):
        """Test that invalid gender choices are rejected with 400 Bad Request."""
        data = {
            "name": "API Patient",
            "date_of_birth": "1992-02-02",
            "gender": "X",  # Invalid choice
            "contact_number": "+19876543210"
        }
        response = authenticated_client.post(self.list_url, data, format='json')
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "gender" in response.data['errors']

    def test_update_patient_ownership_transfer_blocked(self, authenticated_client, mock_user, other_user):
        """Test that attempting to change the owner via PUT or PATCH is ignored."""
        patient = Patient.objects.create(
            name="My Patient", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000000", owner=mock_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        # Try to reassign ownership
        data = {
            "name": "My Patient Changed",
            "date_of_birth": "1980-01-01",
            "gender": "M",
            "contact_number": "+10000000000",
            "owner": other_user.id  # Attempting to assign to User B
        }
        
        response = authenticated_client.put(detail_url, data, format='json')
        assert response.status_code == status.HTTP_200_OK
        
        patient.refresh_from_db()
        assert patient.name == "My Patient Changed"
        # The owner should definitively remain mock_user
        assert patient.owner == mock_user

        # Also test PATCH
        patch_data = {"owner": other_user.id}
        response_patch = authenticated_client.patch(detail_url, patch_data, format='json')
        assert response_patch.status_code == status.HTTP_200_OK
        patient.refresh_from_db()
        assert patient.owner == mock_user

    def test_partial_update_patient(self, authenticated_client, mock_user):
        """Test PATCH partial update of a Patient."""
        patient = Patient.objects.create(
            name="Old Name", date_of_birth="1980-01-01", 
            gender="O", contact_number="+10000000000", owner=mock_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        data = {
            "name": "New Patched Name"
        }
        response = authenticated_client.patch(detail_url, data, format='json')
        assert response.status_code == status.HTTP_200_OK
        
        patient.refresh_from_db()
        assert patient.name == "New Patched Name"
        assert patient.contact_number == "+10000000000"  # Unchanged
        assert patient.gender == "O"

    def test_partial_update_patient_unauthorized(self, authenticated_client, other_user):
        """Test that a user cannot PATCH another user's patient."""
        patient = Patient.objects.create(
            name="Other Patient", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000001", owner=other_user
        )
        detail_url = reverse('patient-detail', args=[patient.id])
        
        data = {
            "name": "Hacked Name"
        }
        response = authenticated_client.patch(detail_url, data, format='json')
        assert response.status_code == status.HTTP_404_NOT_FOUND
        
        patient.refresh_from_db()
        assert patient.name == "Other Patient"

@pytest.fixture
def test_doctor(db):
    return Doctor.objects.create(
        name="Dr. API",
        specialization="General",
        contact_number="+1111111111",
        email="api@doctor.com"
    )

@pytest.mark.django_db
class TestPatientDoctorMappingAPI:
    def setup_method(self):
        self.list_url = reverse('mapping-list')

    def test_workflow_map_fetch_delete(self, authenticated_client, mock_user, test_doctor):
        """Integration test for Mapping workflows (Prompt 30)."""
        patient = Patient.objects.create(
            name="Workflow Patient", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000000", owner=mock_user
        )
        
        # 1. Successfully map doctor to patient.
        data = {"patient": patient.id, "doctor": test_doctor.id}
        response = authenticated_client.post(self.list_url, data, format='json')
        assert response.status_code == status.HTTP_201_CREATED
        mapping_id = response.data['id']
        
        # 2. Fetch doctors for a specific patient.
        response = authenticated_client.get(self.list_url + f"?patient_id={patient.id}")
        assert response.status_code == status.HTTP_200_OK
        results = response.data.get('results', response.data) if isinstance(response.data, dict) else response.data
        assert len(results) == 1
        assert results[0]['doctor'] == test_doctor.id
        
        # 3. Delete mapping.
        detail_url = reverse('mapping-detail', args=[mapping_id])
        response = authenticated_client.delete(detail_url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert PatientDoctorMapping.objects.count() == 0

    def test_map_doctor_to_other_users_patient(self, authenticated_client, other_user, test_doctor):
        """Integration test: Attempt to map doctor to a patient owned by DIFFERENT user."""
        other_patient = Patient.objects.create(
            name="Other Patient", date_of_birth="1980-01-01", 
            gender="M", contact_number="+10000000001", owner=other_user
        )
        data = {"patient": other_patient.id, "doctor": test_doctor.id}
        response = authenticated_client.post(self.list_url, data, format='json')
        # Must fail with 400 because serializer validation blocks it
        assert response.status_code == status.HTTP_400_BAD_REQUEST

@pytest.mark.django_db(transaction=True)
def test_mapping_concurrency_race_condition(mock_user, test_doctor):
    """Concurrency test using ThreadPoolExecutor to catch TOCTOU race conditions (Prompt 29)."""
    patient = Patient.objects.create(
        name="Concurrency Patient", date_of_birth="1980-01-01", 
        gender="M", contact_number="+10000000000", owner=mock_user
    )
    list_url = reverse('mapping-list')
    data = {"patient": patient.id, "doctor": test_doctor.id}
    
    def make_request():
        from rest_framework.test import APIClient
        from django.db import connections
        client = APIClient()
        client.force_authenticate(user=mock_user)
        response = client.post(list_url, data, format='json')
        connections.close_all()
        return response

    num_requests = 5
    with concurrent.futures.ThreadPoolExecutor(max_workers=num_requests) as executor:
        futures = [executor.submit(make_request) for _ in range(num_requests)]
        results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
    from django.db import connections
    connections.close_all()
        
    status_codes = [r.status_code for r in results]
    
    # Exactly one should succeed (201)
    assert status_codes.count(status.HTTP_201_CREATED) == 1
    # The others must fail (400)
    assert status_codes.count(status.HTTP_400_BAD_REQUEST) == num_requests - 1
