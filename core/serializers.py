
from rest_framework import serializers

from .models import (
    Patient,
    Doctor,
    Appointment,
    Payment,
    Service
)


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = "__all__"


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = "__all__"


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = "__all__"


class AppointmentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(
        source="patient.name",
        read_only=True
    )

    doctor_name = serializers.CharField(
        source="doctor.name",
        read_only=True
    )

    service_name = serializers.CharField(
        source="service.name",
        read_only=True
    )

    class Meta:
        model = Appointment
        fields = "__all__"


class PaymentSerializer(serializers.ModelSerializer):
    patient_name = serializers.CharField(
        source="patient.name",
        read_only=True
    )

    class Meta:
        model = Payment
        fields = "__all__"


from datetime import date, datetime, time, timedelta
from django.utils import timezone
from rest_framework import serializers
class BookingRequestSerializer(serializers.Serializer):
    service = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.filter(is_active=True)
    )

    date = serializers.DateField()
    time = serializers.TimeField()
    reason = serializers.CharField(max_length=250)

    def validate_date(self, value):
        today = timezone.localdate()

        if value < today:
            raise serializers.ValidationError(
                "You cannot book an appointment in the past."
            )

        return value

    def validate_time(self, value):
        if value.second != 0:
            raise serializers.ValidationError(
                "Please select a valid appointment time."
            )

        return value

    def validate_reason(self, value):
        value = value.strip()

        if not value:
            raise serializers.ValidationError(
                "Please describe your dental problem."
            )

        return value

    def validate(self, data):
        appointment_date = data["date"]
        appointment_time = data["time"]

        if appointment_date == timezone.localdate():
            selected_time = timezone.make_aware(
                datetime.combine(appointment_date, appointment_time)
            )

            if selected_time <= timezone.now():
                raise serializers.ValidationError({
                    "time": "Please select a future time."
                })

        return data

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers

from .models import Patient

User = get_user_model()


class PatientRegistrationSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=11)
    age = serializers.IntegerField(min_value=1)
    gender = serializers.ChoiceField(
        choices=Patient.GENDER_CHOICES
    )
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )
    confirm_password = serializers.CharField(
        write_only=True
    )

    def validate_email(self, value):
        value = value.strip().lower()

        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )

        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError(
                "This email is already registered."
            )

        return value

    def validate_phone(self, value):
        if not value.isdigit():
            raise serializers.ValidationError(
                "Phone must contain numbers only."
            )

        if len(value) != 11:
            raise serializers.ValidationError(
                "Phone number must be 11 digits."
            )

        return value

    def validate(self, data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError({
                "confirm_password": "Passwords do not match."
            })

        validate_password(data["password"])

        return data

    @transaction.atomic
    def create(self, validated_data):
        validated_data.pop("confirm_password")

        password = validated_data.pop("password")
        name = validated_data.pop("name")
        email = validated_data.pop("email")

        user = User.objects.create_user(
            username=email,
            email=email,
            first_name=name,
            password=password
        )

        patient = Patient.objects.create(
            user=user,
            name=name,
            email=email,
            **validated_data
        )

        return patient



class MyAppointmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment
        fields = [
            "id",
            "doctor",
            "service",
            "date",
            "time",
            "reason",
            "status",
            "duration_minutes",
        ]


class MyPaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id",
            "amount",
            "method",
            "date",
            "note",
        ]
