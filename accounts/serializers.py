
from django.contrib.auth.password_validation import validate_password
from django.core.validators import RegexValidator
from rest_framework import serializers

from .models import User
from appointments.models import Appointment


phone_validator = RegexValidator(
    regex=r'^09\d{9}$',
    message='شماره موبایل باید با 09 شروع شود و ۱۱ رقم باشد.'
)


class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=8,
        validators=[validate_password]
    )

    phone = serializers.CharField(
        required=False,
        allow_blank=True,
        validators=[phone_validator]
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'password',
        ]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class ProfileSerializer(serializers.Serializer):
    username = serializers.CharField()
    first_name = serializers.CharField()
    last_name = serializers.CharField()
    role = serializers.CharField()
    phone = serializers.CharField(allow_blank=True)


class PatientAppointmentSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()
    status_display = serializers.CharField(
        source='get_status_display',
        read_only=True
    )

    class Meta:
        model = Appointment
        fields = [
            'id',
            'doctor_name',
            'date',
            'start_time',
            'end_time',
            'status',
            'status_display',
            'created_at',
        ]

    def get_doctor_name(self, obj):
        return str(obj.doctor)


class PatientListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'is_active',
            'date_joined',
        ]
        read_only_fields = fields


class PatientDetailSerializer(serializers.ModelSerializer):
    appointments = PatientAppointmentSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = User
        fields = [
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'is_active',
            'date_joined',
            'appointments',
        ]
        read_only_fields = fields
