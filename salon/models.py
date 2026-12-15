from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Service(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    duration_minutes = models.PositiveIntegerField(default=30)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to="services/", blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    @property
    def image_url(self):
        image_name = str(self.image)
        if not image_name:
            return ""
        if image_name.startswith("images/"):
            return f"{settings.STATIC_URL}{image_name}"
        return self.image.url

class StaffMember(models.Model):
    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=120, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

def appointment_conflicts(staff_member, appointment_date, appointment_time, duration_minutes, exclude_pk=None):
    start = appointment_time.hour * 60 + appointment_time.minute
    end = start + duration_minutes
    appointments = Appointment.objects.filter(
        staff_member=staff_member,
        appointment_date=appointment_date,
        status__in=["Pending", "Confirmed"],
    )
    if exclude_pk:
        appointments = appointments.exclude(pk=exclude_pk)

    for existing in appointments.select_related("service"):
        existing_start = existing.appointment_time.hour * 60 + existing.appointment_time.minute
        existing_end = existing_start + existing.service.duration_minutes
        if start < existing_end and end > existing_start:
            return True
    return False

class Appointment(models.Model):
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Completed", "Completed"),
        ("Cancelled", "Cancelled"),
    ]
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="salon_appointments")
    service = models.ForeignKey(Service, on_delete=models.PROTECT, related_name="appointments")
    staff_member = models.ForeignKey(StaffMember, on_delete=models.PROTECT, related_name="appointments")
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["appointment_date", "appointment_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["staff_member", "appointment_date", "appointment_time"],
                condition=~models.Q(status="Cancelled"),
                name="unique_active_staff_slot",
            )
        ]

    def clean(self):
        if self.appointment_date and self.appointment_date < timezone.localdate():
            raise ValidationError({"appointment_date": "Please choose today or a future date."})
        if self.staff_member_id and self.appointment_date and self.appointment_time and self.service_id:
            if appointment_conflicts(
                self.staff_member,
                self.appointment_date,
                self.appointment_time,
                self.service.duration_minutes,
                exclude_pk=self.pk,
            ):
                raise ValidationError({
                    "staff_member": "This staff member is unavailable during the selected time."
                })

    def __str__(self):
        return f"{self.customer.username} - {self.service.name} - {self.appointment_date}"
