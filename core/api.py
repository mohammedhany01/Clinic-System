from datetime import datetime
from django.utils import timezone
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db.models import Sum

from rest_framework import viewsets, status
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import (
    AllowAny,
    IsAdminUser,
    IsAuthenticated
)
from rest_framework.authentication import (
    TokenAuthentication,
    SessionAuthentication
)
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

from .models import (
    Patient,
    Doctor,
    Appointment,
    Payment,
    Service
)

from .serializers import (
    PatientSerializer,
    DoctorSerializer,
    AppointmentSerializer,
    PaymentSerializer,
    ServiceSerializer,
    BookingRequestSerializer,
    PatientRegistrationSerializer,
    MyAppointmentSerializer,
    MyPaymentSerializer
)

from .booking import create_appointment
# Admin-only API endpoints

class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [IsAdminUser]
    authentication_classes = [SessionAuthentication]


class DoctorViewSet(viewsets.ModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAdminUser]
    authentication_classes = [SessionAuthentication]


class AppointmentViewSet(viewsets.ModelViewSet):
    queryset = Appointment.objects.select_related(
        "patient", "doctor", "service"
    )
    serializer_class = AppointmentSerializer
    permission_classes = [IsAdminUser]
    authentication_classes = [SessionAuthentication]


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.select_related("patient")
    serializer_class = PaymentSerializer
    permission_classes = [IsAdminUser]
    authentication_classes = [SessionAuthentication]


class ServiceViewSet(viewsets.ModelViewSet):
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    permission_classes = [IsAdminUser]
    authentication_classes = [SessionAuthentication]


# Patient booking endpoint

class CreateBookingView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def post(self, request):

        serializer = BookingRequestSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            patient = request.user.patient_profile
        except Patient.DoesNotExist:
            return Response(
                {"detail": "Your account has no patient profile."},
                status=status.HTTP_400_BAD_REQUEST
            )

        data = serializer.validated_data

        try:
            appointment = create_appointment(
                patient=patient,
                service=data["service"],
                appointment_date=data["date"],
                appointment_time=data["time"],
                reason=data["reason"]
            )

        except DjangoValidationError as error:
            return Response(
                {"detail": error.messages},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            AppointmentSerializer(appointment).data,
            status=status.HTTP_201_CREATED
        )

@api_view(["GET"])
@permission_classes([IsAdminUser])
def dashboard(request):

    total_revenue = Payment.objects.aggregate(
        total=Sum("amount")
    )["total"] or 0

    return Response({
        "patients": Patient.objects.count(),
        "doctors": Doctor.objects.count(),
        "appointments": Appointment.objects.count(),
        "payments": Payment.objects.count(),
        "revenue": total_revenue
    })

class PatientRegisterView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PatientRegistrationSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )

        patient = serializer.save()

        token, created = Token.objects.get_or_create(
            user=patient.user
        )

        return Response({
            "message": "Registration successful.",
            "token": token.key,
            "patient": PatientSerializer(patient).data
        }, status=status.HTTP_201_CREATED)


class PatientLoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        email = request.data.get("email", "").strip().lower()
        password = request.data.get("password", "")

        if not email or not password:
            return Response(
                {"error": "Email and password are required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        user = authenticate(
            request,
            username=email,
            password=password
        )

        if user is None:
            return Response(
                {"error": "Invalid email or password."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            patient = user.patient_profile
        except Patient.DoesNotExist:
            return Response(
                {"error": "Patient account not found."},
                status=status.HTTP_403_FORBIDDEN
            )

        token, created = Token.objects.get_or_create(user=user)

        return Response({
            "message": "Login successful.",
            "token": token.key,
            "patient": PatientSerializer(patient).data
        }, status=status.HTTP_200_OK)
        
class MyAppointmentsView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            patient = request.user.patient_profile
        except Patient.DoesNotExist:
            return Response(
                {"error": "Patient profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        appointments = Appointment.objects.filter(
            patient=patient
        ).order_by("-date", "-time")

        serializer = MyAppointmentSerializer(appointments, many=True)

        return Response(serializer.data)
class CancelAppointmentView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, appointment_id):
        try:
            patient = request.user.patient_profile
        except Patient.DoesNotExist:
            return Response(
                {"error": "Patient profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            appointment = Appointment.objects.get(
                id=appointment_id,
                patient=patient
            )
        except Appointment.DoesNotExist:
            return Response(
                {"error": "Appointment not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        if appointment.status == "Cancelled":
            return Response(
                {"error": "Appointment is already cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if appointment.status not in ["Pending", "Confirmed"]:
            return Response(
                {"error": "This appointment cannot be cancelled."},
                status=status.HTTP_400_BAD_REQUEST
            )



        appointment_datetime = timezone.make_aware(
            datetime.combine(appointment.date, appointment.time)
        )

        if appointment_datetime <= timezone.now():
            return Response(
                {"error": "You cannot cancel a past appointment."},
                status=status.HTTP_400_BAD_REQUEST
            )

        appointment.status = "Cancelled"
        appointment.save(update_fields=["status"])

        return Response({
            "message": "Appointment cancelled successfully.",
            "appointment": AppointmentSerializer(appointment).data
        }, status=status.HTTP_200_OK)

class MyPaymentsView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            patient = request.user.patient_profile
        except Patient.DoesNotExist:
            return Response(
                {"error": "Patient profile not found."},
                status=status.HTTP_404_NOT_FOUND
            )

        payments = Payment.objects.filter(
            patient=patient
        ).order_by("-date", "-id")

        serializer = MyPaymentSerializer(payments, many=True)

        return Response(serializer.data)