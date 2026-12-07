from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AppointmentForm
from .models import Appointment


@login_required
def appointment_list(request):
    """Show the signed-in user's appointments."""
    appointments = (
        Appointment.objects
        .filter(owner=request.user)
        .select_related("pet")
        .order_by("appointment_date")
    )
    return render(
        request,
        "appointments/appointment_list.html",
        {"appointments": appointments},
    )


@login_required
def appointment_create(request):
    """Book an appointment."""
    form = AppointmentForm(request.POST or None)

    form.fields["pet"].queryset = request.user.pets.all()
    if form.is_valid():
        appointment = form.save(commit=False)
        appointment.owner = request.user
        appointment.save()
        return redirect("appointment_list")

    return render(
        request,
        "appointments/booking_form.html",
        {"form": form, "has_pets": request.user.pets.exists()},
    )


@login_required
def appointment_update(request, pk):
    """Edit one of the signed-in user's appointments."""
    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        owner=request.user,
    )
    form = AppointmentForm(request.POST or None, instance=appointment)

    form.fields["pet"].queryset = request.user.pets.all()
    if form.is_valid():
        form.save()
        return redirect("appointment_list")

    return render(
        request,
        "appointments/booking_form.html",
        {
            "form": form,
            "appointment": appointment,
            "has_pets": request.user.pets.exists(),
        },
    )


@login_required
def appointment_delete(request, pk):
    """Delete one of the signed-in user's appointments."""
    appointment = get_object_or_404(
        Appointment,
        pk=pk,
        owner=request.user,
    )

    if request.method == "POST":
        appointment.delete()
        return redirect("appointment_list")

    return render(
        request,
        "appointments/appointment_confirm_delete.html",
        {"appointment": appointment},
    )