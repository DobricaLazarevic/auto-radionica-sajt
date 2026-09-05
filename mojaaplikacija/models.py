from django.db import models
from django.contrib.auth.models import User

class Customer(models.Model):
    user = models.OneToOneField(User, null=True, blank=True, on_delete=models.CASCADE)
    name = models.CharField(max_length=200, null=True)
    phone = models.CharField(max_length=200, null=True)
    email = models.CharField(max_length=200, null=True)
    profile_pic = models.ImageField(default="avatar.png", null=True, blank=True)
    date_created = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return self.name if self.name else "Klijent"
    
class Mechanic(models.Model):
    SPECIALITY_CHOISES = (
        ('Mehanika - Mali/Veliki servis', 'Mehanika - Mali/Veliki servis'),
        ('Automehanika i Dijagnostika', 'Automehanika i Dijagnostika'),
        ('Limarija i Farbanje', 'Limarija i Farbanje'),
        ('Sve vrste popravki', 'Sve vrste popravki')
    )
    name = models.CharField(max_length=200, null=True, verbose_name="Ime")
    speciality = models.CharField(max_length=200, null=True, choices=SPECIALITY_CHOISES, verbose_name="Specijalnost") 
    phone = models.CharField(max_length=50, null=True, blank=True, verbose_name="Broj telefona")

    def __str__(self):
        return f"{self.name} ({self.speciality})"


class Appointment(models.Model):
    STATUS = (
        ('Na čekanju', 'Na čekanju'),
        ('U radu', 'U radu'),
        ('Zavrseno', 'Zavrseno'),
        ('Otkazano', 'Otkazano')
    )

    customer = models.ForeignKey(Customer, null=True, on_delete=models.SET_NULL)
    mechanic = models.ForeignKey(Mechanic, null=True, on_delete=models.SET_NULL)

    #Podaci o vozilu
    car_brand = models.CharField(max_length=100, null=True, verbose_name="Marka automobila")
    car_model = models.CharField(max_length=100, null=True, verbose_name="Model automobila")

    # Datum i vreme zakazivanja
    date = models.DateField(null=True, verbose_name="Datum")
    time_slot = models.TimeField(null=True)

    description = models.TextField(null=True, blank=True, verbose_name="Opis kvara/ Usluga")
    status = models.CharField(max_length=200, null=True, choices=STATUS, default='Na čekanju')
    date_created = models.DateTimeField(auto_now_add=True, null=True)

    def __str__(self):
        return f"{self.car_brand} {self.car_model} - {self.date} u {self.time_slot}"

# Create your models here.
