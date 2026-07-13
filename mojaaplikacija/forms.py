from django.forms import ModelForm
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import *

class CutomerForm(ModelForm):
    class Meta:
        model = Customer
        fields = '__all__'
        exclude = ['user']


class AppointmentForm(ModelForm):
    class Meta:
        model = Appointment
        fields = ['mechanic', 'car_brend', 'car model', 'date', 'time_slot', 'description', 'status']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'time_slot': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
        }

    # Validacija da se spreci duplo zakazivanje istog majstora
    def clean(self):
        cleaned_data = super().clean()
        mechanic = cleaned_data.get('mechanic')
        date = cleaned_data.get('date')
        time_slot = cleaned_data.get('time_slot')

        if mechanic and date and time_slot:
            # Proveravamo da li vec postoji termin za tog majstora u to vreme
            exists = Appointment.objects.filter(mechanic=mechanic, date=date, time_slot=time_slot).exists()
            if exists:
                raise forms.ValidationError(f"Majstor {mechanic.name} je vec zauzet u tom terminu ({date} u {time_slot}). Izaberite drugog majstora ili drugo vreme.")

        return cleaned_data

class CreateUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email']            