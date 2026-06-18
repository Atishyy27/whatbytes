from rest_framework import viewsets, mixins
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsOwner
from .models import Patient, PatientDoctorMapping
from .serializers import PatientSerializer, PatientDoctorMappingSerializer

class PatientViewSet(viewsets.ModelViewSet):
    """
    ViewSet for viewing and editing Patient instances.
    Enforces strict ownership access via permissions and queryset filtering.
    """
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        """
        CRITICAL: Filter queryset so a user can ONLY see their own patients.
        This prevents data leaks at the query level.
        Added select_related('owner') to prevent N+1 queries.
        """
        return Patient.objects.select_related('owner').filter(owner=self.request.user).order_by('id')

class PatientDoctorMappingViewSet(mixins.CreateModelMixin,
                                  mixins.ListModelMixin,
                                  mixins.RetrieveModelMixin,
                                  mixins.DestroyModelMixin,
                                  viewsets.GenericViewSet):
    """
    ViewSet for PatientDoctorMapping.
    Supports POST, GET (all), GET by patient_id, and DELETE.
    """
    serializer_class = PatientDoctorMappingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        CRITICAL: Filter to only show mappings for the user's patients,
        and use select_related to prevent N+1 query performance issues.
        """
        queryset = PatientDoctorMapping.objects.select_related('patient', 'doctor').filter(
            patient__owner=self.request.user
        )
        
        patient_id = self.request.query_params.get('patient_id')
        if patient_id:
            queryset = queryset.filter(patient_id=patient_id)
            
        return queryset.order_by('id')
