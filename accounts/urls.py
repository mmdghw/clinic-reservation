
from django.urls import path

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from .views import (
    RegisterView,
    ProfileView,
    PatientListView,
    PatientDetailView,
    PatientActivationView,
)


urlpatterns = [
    path(
        'register/',
        RegisterView.as_view(),
        name='register'
    ),

    path(
        'login/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair'
    ),

    path(
        'token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),

    path(
        'profile/',
        ProfileView.as_view(),
        name='profile'
    ),

    path(
        'admin/patients/',
        PatientListView.as_view(),
        name='admin-patient-list'
    ),

    path(
        'admin/patients/<int:patient_id>/',
        PatientDetailView.as_view(),
        name='admin-patient-detail'
    ),

    path(
        'admin/patients/<int:patient_id>/activation/',
        PatientActivationView.as_view(),
        name='admin-patient-activation'
    ),
]
