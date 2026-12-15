from django.contrib import admin
from .models import Service, StaffMember, Appointment

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_minutes", "price", "is_active")
    fields = ("name", "description", "duration_minutes", "price", "image", "is_active")
    search_fields = ("name",)

@admin.register(StaffMember)
class StaffMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "specialty", "is_active")

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("customer", "service", "staff_member", "appointment_date", "appointment_time", "status")
    list_filter = ("status", "appointment_date", "service")
    search_fields = ("customer__username", "service__name")
