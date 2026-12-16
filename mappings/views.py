from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from doctors.models import Doctor
from doctors.serializers import DoctorSerializer
from patients.models import Patient
from .models import Mapping
from .serializers import MappingSerializer


class MappingListCreateView(generics.ListCreateAPIView):
    serializer_class = MappingSerializer

    def get_queryset(self):
        return (
            Mapping.objects.filter(patient__created_by=self.request.user)
            .select_related('patient', 'doctor')
            .order_by('-created_at')
        )


class MappingDetailView(APIView):
    def get(self, request, id):
        patient = get_object_or_404(Patient, id=id, created_by=request.user)
        doctors = Doctor.objects.filter(mappings__patient=patient).order_by('id')
        serializer = DoctorSerializer(doctors, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def delete(self, request, id):
        mapping = get_object_or_404(Mapping, id=id, patient__created_by=request.user)
        mapping.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
