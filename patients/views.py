from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from core.permissions import IsOwner
from .models import Patient
from .serializers import PatientSerializer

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
        """
        return Patient.objects.filter(owner=self.request.user)
