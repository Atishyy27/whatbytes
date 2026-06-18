import re
from datetime import date
from django.db import IntegrityError
from rest_framework import serializers
from .models import Patient, PatientDoctorMapping

class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = ['id', 'name', 'date_of_birth', 'gender', 'contact_number', 'owner', 'created_at', 'updated_at']
        read_only_fields = ['owner', 'created_at', 'updated_at']

    def validate_contact_number(self, value):
        # E.164 format regex pattern: optionally starts with +, followed by 10-15 digits
        if not re.match(r'^\+?[1-9]\d{1,14}$', value):
            raise serializers.ValidationError("Contact number must be entered in the format: '+999999999'. Up to 15 digits allowed.")
        return value

    def validate_date_of_birth(self, value):
        if value > date.today():
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        return value

    def create(self, validated_data):
        # Automatically populate owner from request.user
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['owner'] = request.user
        return super().create(validated_data)

class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = PatientDoctorMapping
        fields = ['id', 'patient', 'doctor', 'assigned_at', 'created_at', 'updated_at']
        read_only_fields = ['assigned_at', 'created_at', 'updated_at']

    def validate(self, data):
        request = self.context.get('request')
        if not request or not request.user:
            raise serializers.ValidationError("Authentication credentials were not provided.")

        patient = data.get('patient')
        if patient and patient.owner != request.user:
            raise serializers.ValidationError({"patient": "You do not have permission to assign this patient to a doctor."})
            
        return data

    def create(self, validated_data):
        try:
            return super().create(validated_data)
        except IntegrityError:
            raise serializers.ValidationError(
                {"non_field_errors": ["Doctor already assigned to patient."]}
            )
