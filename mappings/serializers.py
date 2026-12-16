from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from .models import Mapping


class MappingSerializer(serializers.ModelSerializer):
    patient_name = serializers.ReadOnlyField(source='patient.name')
    doctor_name = serializers.ReadOnlyField(source='doctor.name')

    class Meta:
        model = Mapping
        fields = ['id', 'patient', 'patient_name', 'doctor', 'doctor_name', 'created_at']
        read_only_fields = ['id', 'created_at']
        validators = []

    def validate(self, attrs):
        request = self.context.get('request')
        patient = attrs['patient']
        doctor = attrs['doctor']

        if request and patient.created_by != request.user:
            raise PermissionDenied("You can only assign doctors to your own patients.")

        if Mapping.objects.filter(patient=patient, doctor=doctor).exists():
            raise serializers.ValidationError("This doctor is already assigned to this patient.")

        return attrs
