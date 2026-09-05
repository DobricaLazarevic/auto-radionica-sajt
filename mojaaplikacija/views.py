from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group

from .models import Customer, Mechanic, Appointment
from .forms import AppointmentForm, CreateUserForm, CustomerForm, MechanicForm
from .decorators import unauthenticaded_user, allowed_users, admin_only


@unauthenticaded_user
def registerPage(request):
    form = CreateUserForm()
    if request.method == 'POST':
        form = CreateUserForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')

            group = Group.objects.get(name='customer')
            user.groups.add(group)

            messages.success(request, f'Nalog je uspešno kreiran za {username}')
            return redirect('login')

    context = {'form': form}
    return render(request, 'accounts/register.html', context)


@unauthenticaded_user
def loginPage(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Korisničko ime ili lozinka nisu ispravni')

    context = {}
    return render(request, 'accounts/login.html', context)


def logoutUser(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
@admin_only
def home(request):
    appointments = Appointment.objects.all().order_by('-date_created')
    customers = Customer.objects.all()

    total_customers = customers.count()
    total_appointments = appointments.count()
    pending = appointments.filter(status='Na čekanju').count()
    approved = appointments.filter(status='Odobreno').count()
    in_progress = appointments.filter(status='U radu').count()
    finished = appointments.filter(status='Završeno').count()

    context = {
        'appointments': appointments,
        'customers': customers,
        'total_customers': total_customers,
        'total_appointments': total_appointments,
        'pending': pending,
        'approved': approved,
        'in_progress': in_progress,
        'finished': finished,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required(login_url='login')
@allowed_users(allowed_roles=['customer'])
def userPage(request):
    customer = request.user.customer
    appointments = customer.appointment_set.all().order_by('-date')
    total_appointments = appointments.count()

    context = {
        'customer': customer,
        'appointments': appointments,
        'total_appointments': total_appointments,
    }
    return render(request, 'accounts/user.html', context)


@login_required(login_url='login')
@admin_only
def mechanics_list(request):
    mechanics = Mechanic.objects.all()
    form = MechanicForm()

    if request.method == 'POST':
        form = MechanicForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Novi majstor je uspesno dodat.")
        return redirect('mechanics')
    
    context = {'mechanics': mechanics, 'form': form}
    return render(request, 'accounts/mechanics.html', context)

@login_required(login_url='login')
@admin_only
def updateMechanic(request, pk):
    mechanics = get_object_or_404(Mechanic, id=pk)
    form = MechanicForm(instance=mechanics)

    if request.method == 'POST':
        form = MechanicForm(request.POST, instance=mechanics)
        if form.is_valid():
            form.save()
            messages.success(request, f"Podaci za majstora {mechanics.name} su uspesno azurirani.")
        return redirect('mechanics')
    
    context = {'mechanics': mechanics, 'form': form}
    return render(request, 'accounts/update_mechanics.html', context)

@login_required(login_url='login')
@admin_only
def deleteMechanic(request, pk):
    mechanics = get_object_or_404(Mechanic, id=pk)

    if request.method == 'POST':
        mechanics.delete()
        messages.success(request, f"Majstor {mechanics.name} je uspesno obrisan.")
        return redirect('mechanics')
    
    context = {'item': mechanics}
    return render(request, 'accounts/delete.html', context)


@login_required(login_url='login')
@admin_only
def customer(request, pk):
    customer = Customer.objects.get(id=pk)
    appointments = customer.appointment_set.all()
    appointment_count = appointments.count()

    context = {
        'customer': customer,
        'appointments': appointments,
        'appointment_count': appointment_count,
    }
    return render(request, 'accounts/customer.html', context)


@login_required(login_url='login')
@allowed_users(allowed_roles=['admin', 'customer'])
def createAppointment(request, pk):
    customer = Customer.objects.get(id=pk)
    form = AppointmentForm(user=request.user, initial={'customer': customer})

    if request.method == 'POST':
        form = AppointmentForm(request.POST, user=request.user)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.customer = customer

            # Ako klijent zakazuje, status je obavezno 'Na čekanju'
            if not request.user.is_staff and not request.user.groups.filter(name='admin').exists():
                appointment.status = 'Na čekanju'

            appointment.save()
            messages.success(request, "Termin je uspešno poslat na pregled i čeka odobrenje radionice.")
            return redirect('/')

    context = {'form': form, 'customer': customer}
    return render(request, 'accounts/appointment_form.html', context)


@login_required(login_url='login')
@allowed_users(allowed_roles=['admin'])
def updateAppointment(request, pk):
    appointment = Appointment.objects.get(id=pk)
    form = AppointmentForm(instance=appointment, user=request.user)

    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f"Termin #{appointment.id} je uspešno izmenjen.")
            return redirect('/')

    context = {'form': form}
    return render(request, 'accounts/appointment_form.html', context)


@login_required(login_url='login')
@allowed_users(allowed_roles=['admin'])
def deleteAppointment(request, pk):
    appointment = Appointment.objects.get(id=pk)
    if request.method == "POST":
        appointment.delete()
        messages.success(request, "Termin je uspešno obrisan.")
        return redirect('home')

    context = {'item': appointment}
    return render(request, 'accounts/delete.html', context)


@login_required(login_url='login')
@admin_only
def changeAppointmentStatus(request, pk, action):
    appointment = get_object_or_404(Appointment, id=pk)

    status_mapping = {
        'approve': 'Odobreno',
        'in_progress': 'U radu',
        'finish': 'Završeno',
        'reject': 'Odbijeno',
    }

    if action in status_mapping:
        appointment.status = status_mapping[action]
        appointment.save()
        messages.success(request, f"Termin #{appointment.id} je postavljen na: {status_mapping[action]}")

    return redirect('home')


@login_required(login_url='login')
@allowed_users(allowed_roles=['customer'])
def accountSettings(request):
    customer = request.user.customer
    form = CustomerForm(instance=customer)

    if request.method == 'POST':
        form = CustomerForm(request.POST, request.FILES, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, "Podešavanja profila su uspešno sačuvana.")

    context = {'form': form}
    return render(request, 'accounts/account_settings.html', context)