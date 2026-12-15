
from django.urls import path

from .views import (
    AppointmentCreateView,
    MyAppointmentsView,
    AppointmentCancelView,
    AdminAppointmentsView,
    AdminAppointmentStatusView,
    AvailableSlotsView,
)


urlpatterns = [
    path(
        '',
        AppointmentCreateView.as_view(),
        name='appointment-create'
    ),

    path(
        'my/',
        MyAppointmentsView.as_view(),
        name='my-appointments'
    ),

    path(
        '<int:pk>/cancel/',
        AppointmentCancelView.as_view(),
        name='appointment-cancel'
    ),

    path(
        'all/',
        AdminAppointmentsView.as_view(),
        name='admin-appointments'
    ),

    path(
        '<int:pk>/status/',
        AdminAppointmentStatusView.as_view(),
        name='admin-appointment-status'
    ),

    path(
        'available-slots/',
        AvailableSlotsView.as_view(),
        name='available-slots'
    ),
]

