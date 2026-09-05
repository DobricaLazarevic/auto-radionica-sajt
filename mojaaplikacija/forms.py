from datetime import time, date as dt_date
from django.forms import ModelForm
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Customer, Appointment, Mechanic


class CustomerForm(ModelForm):
    class Meta:
        model = Customer
        fields = '__all__'
        exclude = ['user']


class MechanicForm(ModelForm):
    class Meta:
        model = Mechanic
        fields = ['name', 'speciality', 'phone']
        labels = {
            'name': 'Ime i prezime',
            'speciality': 'Specijalnost',
            'phone': 'Broj telefona',
        }
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ime i prezime majstora',}),
            'speciality': forms.Select(attrs={'class': 'form-control', 'placeholder': 'Specijalnost ',}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Broj telefona'}),
            
        }        


HOUR_CHOICES = [
    ('', 'Izaberite vreme '),
    ('07:00:00', '07:00'),
    ('08:00:00', '08:00'),
    ('09:00:00', '09:00'),
    ('10:00:00', '10:00'),
    ('11:00:00', '11:00'),
    ('12:00:00', '12:00'),
    ('13:00:00', '13:00'),
    ('14:00:00', '14:00'),
    ('15:00:00', '15:00'),
    ('16:00:00', '16:00'),
    ('17:00:00', '17:00'),
]


class AppointmentForm(ModelForm):
    time_slot = forms.ChoiceField(
        choices=HOUR_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Vreme servisa"
    )

    class Meta:
        model = Appointment
        fields = ['mechanic', 'car_brand', 'car_model', 'date', 'time_slot', 'description', 'status']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'mechanic': forms.Select(attrs={'class': 'form-control'}),
            'car_brand': forms.TextInput(attrs={'class': 'form-control'}),
            'car_model': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        # Izdvajamo user objekat poslat iz views.py
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        # Ako korisnik nije staff/admin, uklanjamo mogućnost biranja statusa
        if user and not user.is_staff and not user.groups.filter(name='admin').exists():
            if 'status' in self.fields:
                del self.fields['status']

    def clean_date(self):
        appointment_date = self.cleaned_data.get('date')

        if appointment_date:
            if appointment_date < dt_date.today():
                raise forms.ValidationError("Nije moguće zakazati termin u prošlosti.")

            if appointment_date.weekday() >= 5:
                raise forms.ValidationError("Radionica ne radi vikendom. Molimo izaberite radni dan.")

        return appointment_date

    def clean(self):
        cleaned_data = super().clean()
        mechanic = cleaned_data.get('mechanic')
        appointment_date = cleaned_data.get('date')
        time_slot = cleaned_data.get('time_slot')

        if mechanic and appointment_date and time_slot:
            query = Appointment.objects.filter(mechanic=mechanic, date=appointment_date, time_slot=time_slot)
            if self.instance.pk:
                query = query.exclude(pk=self.instance.pk)

            if query.exists():
                slot_display = str(time_slot)[:5]
                raise forms.ValidationError(
                    f"Majstor {mechanic.name} je već zauzet u tom terminu ({appointment_date} u {slot_display}). Izaberite drugo vreme ili drugog majstora."
                )

        return cleaned_data


class CreateUserForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username', 'email']


