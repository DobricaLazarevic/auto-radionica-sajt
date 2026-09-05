from django.urls import path, include

from django.contrib.auth import views as auth_views
from . import views




urlpatterns = [
    path('register/', views.registerPage, name ="register"),
    path('login/', views.loginPage, name ="login"),
    path('logout/', views.logoutUser, name ="logout"),

    path('', views.home, name="home"),
    path('user/', views.userPage, name="user-page"),

    path('account/', views.accountSettings, name="account"),


    path('mechanics/', views.mechanics_list, name='mechanics'),
    path('delete_mechanic/<str:pk>/', views.deleteMechanic, name="delete_mechanic"),
    path('update_mechanic/<str:pk>/', views.updateMechanic, name="update_mechanic"),
    path('customer/<str:pk>/', views.customer, name="customer"),
    
    
    path('create_appointment/<str:pk>/', views.createAppointment, name="create_appointment"),
    path('update_appointment/<str:pk>/', views.updateAppointment, name="update_appointment"),
    path('delete_appointment/<str:pk>/', views.deleteAppointment, name="delete_appointment"),
    path('status_appointment/<str:pk>/<str:action>/', views.changeAppointmentStatus, name='change_status'),

    path('reset_password/',
      auth_views.PasswordResetView.as_view(template_name="accounts/password_reset.html"),
      name="reset_password"),
    path('reset_password_sent/',
      auth_views.PasswordResetDoneView.as_view(template_name="accounts/password_reset_sent.html"),
      name="password_reset_done"),
    path('reset/<uidb64>/<token>/',
      auth_views.PasswordResetConfirmView.as_view(template_name="accounts/password_reset_form.html"),
      name="password_reset_confirm"),
    path('reset_password_complete/',
      auth_views.PasswordResetCompleteView.as_view(template_name="accounts/password_reset_done.html"),
      name="password_reset_complete"),
    
]

