
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    DoctorListView,
    DoctorScheduleListView,
    DoctorAdminViewSet,
    DoctorScheduleAdminViewSet,
)

router = DefaultRouter()

router.register(
    'admin/doctors',
    DoctorAdminViewSet,
    basename='admin-doctors'
)

router.register(
    'admin/schedules',
    DoctorScheduleAdminViewSet,
    basename='admin-doctor-schedules'
)

urlpatterns = [
    path('', DoctorListView.as_view(), name='doctor-list'),

    path(
        '<int:doctor_id>/schedules/',
        DoctorScheduleListView.as_view(),
        name='doctor-schedules'
    ),

    path('', include(router.urls)),
]
