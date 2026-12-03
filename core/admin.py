
from django.contrib import admin
from .models import (
    Patient,
    Doctor,
    Appointment,
    Payment,
    Service,
    PriceNegotiation,
    PriceOffer,
    DoctorSchedule
)


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'age', 'gender', 'user')
    search_fields = ('name', 'phone', 'email')


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialty', 'phone', 'email')
    search_fields = ('name', 'specialty')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
    'patient',
    'service',
    'doctor',
    'date',
    'time',
    'duration_minutes',
    'status'
)
    list_filter = ('status', 'date', 'doctor')
    search_fields = ('patient__name', 'doctor__name')


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'amount', 'method', 'date')
    list_filter = ('method', 'date')
    search_fields = ('patient__name',)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialty', 'min_price', 'max_price', 'is_active')
    list_filter = ('specialty', 'is_active')
    search_fields = ('name', 'specialty')


@admin.register(PriceNegotiation)
class PriceNegotiationAdmin(admin.ModelAdmin):
    list_display = ('patient', 'service', 'initial_price', 'agreed_price', 'status', 'created_at')
    list_filter = ('status', 'service')
    search_fields = ('patient__name', 'service__name')
    readonly_fields = ('created_at',)


@admin.register(PriceOffer)
class PriceOfferAdmin(admin.ModelAdmin):
    list_display = ('negotiation', 'offered_by', 'amount', 'created_at')
    list_filter = ('offered_by',)
    readonly_fields = ('created_at',)

@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = (
        'doctor',
        'day',
        'start_time',
        'end_time',
        'is_active'
    )
    list_filter = ('day', 'is_active', 'doctor')