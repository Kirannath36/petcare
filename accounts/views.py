from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PetForm
from .models import Pet


def home(request):
    return render(request, "home.html")


def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("login")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def pet_list(request):
    pets = Pet.objects.filter(owner=request.user)
    return render(request, "accounts/pet_list.html", {"pets": pets})

@login_required
def pet_create(request):
    form = PetForm(request.POST or None)
    if form.is_valid():
        pet = form.save(commit=False)
        pet.owner = request.user
        pet.save()
        return redirect("pet_list")
    return render(request, "accounts/pet_form.html", {"form": form})

@login_required
def pet_update(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    form = PetForm(request.POST or None, instance=pet)
    if form.is_valid():
        form.save()
        return redirect("pet_list")
    return render(request, "accounts/pet_form.html", {"form": form})

@login_required
def pet_delete(request, pk):
    pet = get_object_or_404(Pet, pk=pk, owner=request.user)
    if request.method == "POST":
        pet.delete()
        return redirect("pet_list")
    return render(request, "accounts/pet_confirm_delete.html", {"pet": pet})