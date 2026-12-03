
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .api import (
    PatientViewSet,
    DoctorViewSet,
    AppointmentViewSet,
    PaymentViewSet,
    ServiceViewSet,
    CreateBookingView,
    dashboard,
    PatientRegisterView,
    PatientLoginView,
    MyAppointmentsView,
    MyPaymentsView,
    CancelAppointmentView,
)

router = DefaultRouter()

router.register("patients", PatientViewSet)
router.register("doctors", DoctorViewSet)
router.register("appointments", AppointmentViewSet)
router.register("payments", PaymentViewSet)
router.register("services", ServiceViewSet)
urlpatterns = [
    path(
        "appointments/<int:appointment_id>/cancel/",
        CancelAppointmentView.as_view(),
        name="cancel-appointment"
    ),
    path("my-appointments/", MyAppointmentsView.as_view(), name="my-appointments"),
    path("my-payments/", MyPaymentsView.as_view(), name="my-payments"),
    path("", include(router.urls)),
    path("dashboard/", dashboard, name="dashboard"),
    path("bookings/create/", CreateBookingView.as_view(), name="create-booking"),
    path("register/", PatientRegisterView.as_view(), name="patient-register"),
    path("login/", PatientLoginView.as_view(), name="patient-login"),
]