import random
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth.hashers import make_password
from faker import Faker

from users.models import CustomUser
from patients.models import Patient, PatientDoctorMapping
from doctors.models import Doctor

class Command(BaseCommand):
    help = 'Seed the database with dummy data using Faker'

    def handle(self, *args, **kwargs):
        fake = Faker()
        
        NUM_USERS = 50
        NUM_PATIENTS = 500
        NUM_DOCTORS = 100
        NUM_MAPPINGS = 1000

        self.stdout.write("Starting database seeding...")

        with transaction.atomic():
            # 1. Create Users
            self.stdout.write("Generating Users...")
            users_to_create = []
            default_password = make_password('password123')
            
            # Keep track of unique emails to avoid integrity errors
            user_emails = set()
            while len(users_to_create) < NUM_USERS:
                email = fake.unique.email()
                if email not in user_emails:
                    user_emails.add(email)
                    users_to_create.append(
                        CustomUser(email=email, password=default_password)
                    )
            
            CustomUser.objects.bulk_create(users_to_create)
            # Fetch users from DB to get their IDs for foreign keys
            users = list(CustomUser.objects.all())

            # 2. Create Doctors
            self.stdout.write("Generating Doctors...")
            doctors_to_create = []
            doctor_emails = set()
            doctor_phones = set()
            while len(doctors_to_create) < NUM_DOCTORS:
                email = fake.unique.email()
                phone = fake.unique.msisdn()[:15]
                if email not in doctor_emails and phone not in doctor_phones:
                    doctor_emails.add(email)
                    doctor_phones.add(phone)
                    doctors_to_create.append(
                        Doctor(
                            name=fake.name(),
                            specialization=fake.job()[:255],
                            contact_number=phone,
                            email=email
                        )
                    )
            
            Doctor.objects.bulk_create(doctors_to_create)
            doctors = list(Doctor.objects.all())

            # 3. Create Patients
            self.stdout.write("Generating Patients...")
            patients_to_create = []
            genders = [Patient.Gender.MALE, Patient.Gender.FEMALE, Patient.Gender.OTHER]
            
            for _ in range(NUM_PATIENTS):
                patients_to_create.append(
                    Patient(
                        name=fake.name(),
                        date_of_birth=fake.date_of_birth(minimum_age=1, maximum_age=100),
                        gender=random.choice(genders),
                        contact_number=fake.msisdn()[:15],
                        owner=random.choice(users)
                    )
                )
            
            Patient.objects.bulk_create(patients_to_create)
            patients = list(Patient.objects.all())

            # 4. Create Mappings
            self.stdout.write("Generating Patient-Doctor Mappings...")
            mappings_to_create = []
            existing_mappings = set()
            
            while len(mappings_to_create) < NUM_MAPPINGS:
                patient = random.choice(patients)
                doctor = random.choice(doctors)
                
                mapping_pair = (patient.id, doctor.id)
                if mapping_pair not in existing_mappings:
                    existing_mappings.add(mapping_pair)
                    mappings_to_create.append(
                        PatientDoctorMapping(patient=patient, doctor=doctor)
                    )
            
            PatientDoctorMapping.objects.bulk_create(mappings_to_create)

        self.stdout.write(self.style.SUCCESS("Successfully seeded the database!"))
