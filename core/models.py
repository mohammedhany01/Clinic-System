
from django.db import models
from django.conf import settings


class Patient(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female')
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="patient_profile"
    )

    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=11)
    email = models.EmailField(blank=True)
    age = models.PositiveBigIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)

    def __str__(self):
        return self.name


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=100)
    phone = models.CharField(max_length=11)
    email = models.EmailField(blank=True)

    def __str__(self):
        return self.name


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Confirmed', 'Confirmed'),
        ('Pending', 'Pending'),
        ('Cancelled', 'Cancelled')
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT
    )

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.PROTECT
    )

    service = models.ForeignKey(
        'Service',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='appointments'
    )

    duration_minutes = models.PositiveIntegerField(default=30)
    date = models.DateField()
    time = models.TimeField()
    reason = models.CharField(max_length=250)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'date', 'time'],
                condition=models.Q(status__in=['Pending', 'Confirmed']),
                name='unique_doctor_active_appointment_slot'
            )
        ]

    def __str__(self):
        return f"{self.patient}-{self.doctor}"


class Payment(models.Model):
    METHOD_CHOICES = [
        ('Cash', 'Cash'),
        ('Card', 'Card'),
        ('Transfer', 'Transfer')
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT
    )

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    date = models.DateField()
    note = models.CharField(max_length=250, blank=True)

    def __str__(self):
        return f"{self.patient}-{self.amount}"


class Service(models.Model):
    name = models.CharField(max_length=150)
    specialty = models.CharField(max_length=100)
    description = models.TextField()
    min_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_price = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    duration_minutes = models.PositiveIntegerField(default=30)

    def __str__(self):
        return self.name


class PriceNegotiation(models.Model):
    STATUS_CHOICES = [
        ('Open', 'Open'),
        ('Accepted', 'Accepted'),
        ('Rejected', 'Rejected'),
        ('Closed', 'Closed'),
    ]

    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT
    )

    service = models.ForeignKey(
        Service,
        on_delete=models.PROTECT
    )

    conversation = models.JSONField(default=list, blank=True)

    initial_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    agreed_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Open'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient} - {self.service}"


class PriceOffer(models.Model):
    negotiation = models.ForeignKey(
        PriceNegotiation,
        on_delete=models.CASCADE,
        related_name='offers'
    )

    offered_by = models.CharField(max_length=20)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.negotiation} - {self.amount}"


class DoctorSchedule(models.Model):
    DAYS = [
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ]

    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name='schedules'
    )

    day = models.IntegerField(choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.doctor.name} - {self.get_day_display()}"
