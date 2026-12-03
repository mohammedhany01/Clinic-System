
from datetime import datetime, timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Q

from .models import Doctor, Appointment


@transaction.atomic
def create_appointment(patient, service, appointment_date, appointment_time, reason):

    if not service.is_active:
        raise ValidationError("This service is currently unavailable.")

    if service.duration_minutes <= 0:
        raise ValidationError("Invalid service duration.")

    start = datetime.combine(appointment_date, appointment_time)
    end = start + timedelta(minutes=service.duration_minutes)

    if end.date() != appointment_date:
        raise ValidationError("Appointment cannot cross midnight.")
    
    patient_appointments = Appointment.objects.filter(
        patient=patient,
        date=appointment_date,
        status__in=['Pending', 'Confirmed']
    )

    for existing in patient_appointments:
        existing_start = datetime.combine(
            existing.date, existing.time
        )
        existing_end = existing_start + timedelta(
            minutes=existing.duration_minutes
        )

        if start < existing_end and end > existing_start:
            raise ValidationError(
                "You already have an appointment during this time."
            )

    doctors = Doctor.objects.filter(
        specialty__iexact=service.specialty
    ).annotate(
        daily_bookings=Count(
            'appointment',
            filter=Q(
                appointment__date=appointment_date,
                appointment__status__in=['Pending', 'Confirmed']
            )
        )
    ).order_by('daily_bookings', 'id')

    day = appointment_date.weekday()

    for candidate in doctors:

        doctor = Doctor.objects.select_for_update().get(
            pk=candidate.pk
        )

        schedules = doctor.schedules.filter(
            day=day,
            is_active=True,
            start_time__lte=appointment_time,
            end_time__gte=end.time()
        )

        if not schedules.exists():
            continue

        existing_appointments = Appointment.objects.filter(
            doctor=doctor,
            date=appointment_date,
            status__in=['Pending', 'Confirmed']
        )

        is_available = True

        for existing in existing_appointments:

            existing_start = datetime.combine(
                existing.date,
                existing.time
            )

            existing_end = existing_start + timedelta(
                minutes=existing.duration_minutes
            )

            if start < existing_end and end > existing_start:
                is_available = False
                break

        if not is_available:
            continue

        appointment = Appointment.objects.create(
            patient=patient,
            doctor=doctor,
            service=service,
            duration_minutes=service.duration_minutes,
            date=appointment_date,
            time=appointment_time,
            reason=reason,
            status='Pending'
        )

        return appointment

    raise ValidationError(
        "No available doctor was found for this service and time."
    )
