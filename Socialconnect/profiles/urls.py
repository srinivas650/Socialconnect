from django.urls import path
from . import views

urlpatterns = [
    path('users/', views.profile_list, name='profile-list'),
    path('users/<int:user_id>/', views.profile_detail, name='profile-detail'),
    path('users/me/', views.my_profile_update, name='my-profile-update'),
]
