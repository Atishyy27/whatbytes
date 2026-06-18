import pytest
from django.db.utils import IntegrityError
from django.urls import reverse
from rest_framework import status
from .models import Doctor

@pytest.mark.django_db
class TestDoctorModel:
    def test_email_unique_constraint(self):
        Doctor.objects.create(
            name="Dr. Smith",
            specialization="Cardiology",
            contact_number="1234567890",
            email="smith@example.com"
        )
        with pytest.raises(IntegrityError):
            Doctor.objects.create(
                name="Dr. John",
                specialization="Neurology",
                contact_number="0987654321",
                email="smith@example.com"
            )

    def test_contact_number_unique_constraint(self):
        Doctor.objects.create(
            name="Dr. Smith",
            specialization="Cardiology",
            contact_number="1234567890",
            email="smith1@example.com"
        )
        with pytest.raises(IntegrityError):
            Doctor.objects.create(
                name="Dr. John",
                specialization="Neurology",
                contact_number="1234567890",
                email="john@example.com"
            )

@pytest.mark.django_db
class TestDoctorAPI:
    def test_create_doctor(self, authenticated_client):
        url = reverse('doctor-list')
        data = {
            "name": "Dr. Strange",
            "specialization": "Neurosurgery",
            "contact_number": "1112223333",
            "email": "strange@example.com"
        }
        response = authenticated_client.post(url, data)
        assert response.status_code == status.HTTP_201_CREATED
        assert Doctor.objects.count() == 1

    def test_get_doctor_list(self, authenticated_client):
        Doctor.objects.create(name="Dr. Fate", specialization="Magic", contact_number="123", email="fate@example.com")
        url = reverse('doctor-list')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1

    def test_get_doctor_detail(self, authenticated_client):
        doctor = Doctor.objects.create(name="Dr. Fate", specialization="Magic", contact_number="123", email="fate@example.com")
        url = reverse('doctor-detail', args=[doctor.id])
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == doctor.name

    def test_update_doctor(self, authenticated_client):
        doctor = Doctor.objects.create(name="Dr. Fate", specialization="Magic", contact_number="123", email="fate@example.com")
        url = reverse('doctor-detail', args=[doctor.id])
        data = {"name": "Dr. Nabu", "specialization": "Magic", "contact_number": "123", "email": "fate@example.com"}
        response = authenticated_client.put(url, data)
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == "Dr. Nabu"

    def test_delete_doctor(self, authenticated_client):
        doctor = Doctor.objects.create(name="Dr. Fate", specialization="Magic", contact_number="123", email="fate@example.com")
        url = reverse('doctor-detail', args=[doctor.id])
        response = authenticated_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Doctor.objects.count() == 0

    def test_unauthenticated_access(self, unauthenticated_client):
        url = reverse('doctor-list')
        response = unauthenticated_client.get(url)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

@pytest.mark.django_db
class TestDoctorPaginationAndFilter:
    @pytest.fixture(autouse=True)
    def setup_data(self):
        # Create 25 doctors
        for i in range(25):
            spec = "Cardiology" if i < 10 else "General"
            Doctor.objects.create(
                name=f"Dr. Test {i}",
                specialization=spec,
                contact_number=f"555000{i:02d}",
                email=f"test{i}@example.com"
            )

    def test_pagination(self, authenticated_client):
        url = reverse('doctor-list')
        response = authenticated_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 20
        assert response.data['next'] is not None
        assert response.data['count'] == 25

    def test_pagination_page_2(self, authenticated_client):
        url = reverse('doctor-list')
        
        # Get page 1 to store IDs
        response_page1 = authenticated_client.get(url)
        assert response_page1.status_code == status.HTTP_200_OK
        page1_ids = {doc['id'] for doc in response_page1.data['results']}
        
        # Get page 2
        response_page2 = authenticated_client.get(url, {'page': 2})
        assert response_page2.status_code == status.HTTP_200_OK
        
        # Returns exactly 5 records
        assert len(response_page2.data['results']) == 5
        
        # previous URL exists
        assert response_page2.data['previous'] is not None
        
        # next URL is null
        assert response_page2.data['next'] is None
        
        # No IDs overlap with page 1
        page2_ids = {doc['id'] for doc in response_page2.data['results']}
        assert not page1_ids.intersection(page2_ids)

    def test_filtering(self, authenticated_client):
        url = reverse('doctor-list')
        response = authenticated_client.get(url, {'specialization': 'Cardiology'})
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 10
        assert len(response.data['results']) == 10
        for doctor in response.data['results']:
            assert doctor['specialization'] == 'Cardiology'

    def test_searching(self, authenticated_client):
        url = reverse('doctor-list')
        # Search by partial name matching
        response = authenticated_client.get(url, {'search': 'Test 1'})
        assert response.status_code == status.HTTP_200_OK
        # Should match "Dr. Test 1", "Dr. Test 10", "Dr. Test 11" ... "Dr. Test 19", "Dr. Test 21" (12 results total)
        assert response.data['count'] == 12
        
        # Search by partial specialization matching (case-insensitive)
        response_spec = authenticated_client.get(url, {'search': 'cardio'})
        assert response_spec.status_code == status.HTTP_200_OK
        assert response_spec.data['count'] == 10
@pytest.mark.django_db
class TestDoctorAPIValidation:
    @pytest.fixture(autouse=True)
    def setup_data(self):
        Doctor.objects.create(
            name="Existing Doctor",
            specialization="General",
            contact_number="9998887777",
            email="existing@example.com"
        )
        self.url = reverse('doctor-list')
        self.valid_payload = {
            "name": "New Doctor",
            "specialization": "Surgery",
            "contact_number": "1112223333",
            "email": "new@example.com"
        }

    def test_duplicate_email(self, authenticated_client):
        payload = self.valid_payload.copy()
        payload['email'] = "existing@example.com"
        response = authenticated_client.post(self.url, payload)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert response.data['message'] == "Validation Error"
        assert 'email' in response.data['errors']

    def test_duplicate_contact_number(self, authenticated_client):
        payload = self.valid_payload.copy()
        payload['contact_number'] = "9998887777"
        response = authenticated_client.post(self.url, payload)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert response.data['message'] == "Validation Error"
        assert 'contact_number' in response.data['errors']

    def test_malformed_email(self, authenticated_client):
        payload = self.valid_payload.copy()
        payload['email'] = "not-an-email"
        response = authenticated_client.post(self.url, payload)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert response.data['message'] == "Validation Error"
        assert 'email' in response.data['errors']

    def test_missing_required_fields(self, authenticated_client):
        response = authenticated_client.post(self.url, {})
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data['success'] is False
        assert response.data['message'] == "Validation Error"
        assert 'name' in response.data['errors']
        assert 'specialization' in response.data['errors']
        assert 'contact_number' in response.data['errors']
        assert 'email' in response.data['errors']

@pytest.mark.django_db
class TestDoctorSearch:
    @pytest.fixture(autouse=True)
    def setup_data(self):
        Doctor.objects.create(name="John Smith", specialization="Cardiology", contact_number="111", email="johns@example.com")
        Doctor.objects.create(name="Johnny Walker", specialization="Neurology", contact_number="222", email="johnny@example.com")
        Doctor.objects.create(name="Sarah Lee", specialization="Cardiology", contact_number="333", email="sarah@example.com")

    def test_search_by_name_case_insensitive(self, authenticated_client):
        url = reverse('doctor-list')
        response = authenticated_client.get(url, {'search': 'john'})
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 2
        
        names = [doc['name'] for doc in response.data['results']]
        assert "John Smith" in names
        assert "Johnny Walker" in names
        assert "Sarah Lee" not in names

    def test_search_by_specialization_case_insensitive(self, authenticated_client):
        url = reverse('doctor-list')
        response = authenticated_client.get(url, {'search': 'CARDIO'})
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['count'] == 2
        
        names = [doc['name'] for doc in response.data['results']]
        assert "John Smith" in names
        assert "Sarah Lee" in names
        assert "Johnny Walker" not in names
