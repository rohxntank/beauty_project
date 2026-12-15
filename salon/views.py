from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db import IntegrityError
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from datetime import date, time
from .models import Appointment, Service, StaffMember, appointment_conflicts
from .forms import AppointmentForm, ServiceForm
from .models import Appointment, Service, StaffMember

def home(request):
    services = Service.objects.filter(is_active=True)[:3]
    return render(request, "salon/home.html", {"services": services})

@login_required
def dashboard(request):
    if request.user.is_staff:
        appointments = Appointment.objects.select_related("customer", "service", "staff_member")
        context = {
            "total_appointments": appointments.count(),
            "pending_count": appointments.filter(status="Pending").count(),
            "service_count": Service.objects.count(),
            "recent_appointments": appointments[:6],
            "is_admin": True,
        }
    else:
        appointments = Appointment.objects.filter(customer=request.user).select_related("service", "staff_member")
        context = {
            "total_appointments": appointments.count(),
            "pending_count": appointments.filter(status="Pending").count(),
            "service_count": Service.objects.filter(is_active=True).count(),
            "recent_appointments": appointments[:6],
            "is_admin": False,
        }
    return render(request, "salon/dashboard.html", context)

def service_list(request):
    query = request.GET.get("q", "").strip()
    services = Service.objects.filter(is_active=True)
    if request.user.is_staff:
        services = Service.objects.all()
    if query:
        services = services.filter(Q(name__icontains=query) | Q(description__icontains=query))
    return render(request, "salon/service_list.html", {"services": services, "query": query})

@staff_member_required
def service_create(request):
    form = ServiceForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Service added.")
        return redirect("service_list")
    return render(request, "salon/service_form.html", {"form": form, "heading": "Add service"})

@staff_member_required
def service_update(request, pk):
    service = get_object_or_404(Service, pk=pk)
    form = ServiceForm(request.POST or None, request.FILES or None, instance=service)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Service updated.")
        return redirect("service_list")
    return render(request, "salon/service_form.html", {"form": form, "heading": "Edit service"})

@staff_member_required
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == "POST":
        service.delete()
        messages.success(request, "Service deleted.")
        return redirect("service_list")
    return render(request, "salon/confirm_delete.html", {"object": service, "kind": "service"})

@login_required
def appointment_list(request):
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    appointments = Appointment.objects.select_related("customer", "service", "staff_member")
    if not request.user.is_staff:
        appointments = appointments.filter(customer=request.user)
    if query:
        appointments = appointments.filter(
            Q(service__name__icontains=query) |
            Q(staff_member__name__icontains=query) |
            Q(customer__username__icontains=query)
        )
    if status:
        appointments = appointments.filter(status=status)
    return render(request, "salon/appointment_list.html", {
        "appointments": appointments, "query": query, "selected_status": status,
        "status_choices": Appointment.STATUS_CHOICES,
    })

@login_required
def available_staff(request):
    service_id = request.GET.get("service")
    date_value = request.GET.get("date")
    time_value = request.GET.get("time")
    appointment_id = request.GET.get("appointment")

    staff_members = StaffMember.objects.filter(is_active=True)
    available = list(staff_members)

    if service_id and date_value and time_value:
        try:
            service = Service.objects.get(pk=service_id, is_active=True)
            appointment_date = date.fromisoformat(date_value)
            appointment_time = time.fromisoformat(time_value)
        except (Service.DoesNotExist, ValueError, TypeError):
            return JsonResponse({"staff": []})

        exclude_pk = int(appointment_id) if appointment_id and appointment_id.isdigit() else None
        available = [
            staff for staff in staff_members
            if not appointment_conflicts(
                staff,
                appointment_date,
                appointment_time,
                service.duration_minutes,
                exclude_pk=exclude_pk,
            )
        ]

    return JsonResponse({
        "staff": [
            {
                "id": staff.pk,
                "name": staff.name,
                "specialty": staff.specialty,
            }
            for staff in available
        ]
    })

@login_required
def appointment_create(request):
    form = AppointmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        appointment = form.save(commit=False)
        appointment.customer = request.user
        try:
            appointment.full_clean()
            appointment.save()
            messages.success(request, "Appointment booked successfully.")
            return redirect("appointment_list")
        except (IntegrityError, Exception) as exc:
            form.add_error(None, "That staff member already has an appointment at this date and time. Please choose another slot.")
    return render(request, "salon/appointment_form.html", {"form": form, "heading": "Book an appointment"})

@login_required
def appointment_update(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if not request.user.is_staff and appointment.customer_id != request.user.id:
        return render(request, "403.html", status=403)
    if appointment.status in ["Completed", "Cancelled"] and not request.user.is_staff:
        messages.error(request, "This appointment can no longer be edited.")
        return redirect("appointment_list")
    form = AppointmentForm(request.POST or None, instance=appointment)
    if request.method == "POST" and form.is_valid():
        updated = form.save(commit=False)
        if not request.user.is_staff:
            updated.customer = request.user
        try:
            updated.full_clean()
            updated.save()
            messages.success(request, "Appointment updated.")
            return redirect("appointment_list")
        except Exception:
            form.add_error(None, "That appointment slot is unavailable. Choose another.")
    return render(request, "salon/appointment_form.html", {"form": form, "heading": "Edit appointment"})

@login_required
def appointment_cancel(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if not request.user.is_staff and appointment.customer_id != request.user.id:
        return render(request, "403.html", status=403)
    if request.method == "POST":
        appointment.status = "Cancelled"
        appointment.save()
        messages.success(request, "Appointment cancelled.")
        return redirect("appointment_list")
    return render(request, "salon/confirm_delete.html", {"object": appointment, "kind": "appointment"})

@staff_member_required
def appointment_status(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == "POST":
        status = request.POST.get("status")
        if status in dict(Appointment.STATUS_CHOICES):
            appointment.status = status
            appointment.save()
            messages.success(request, "Appointment status updated.")
    return redirect("appointment_list")
