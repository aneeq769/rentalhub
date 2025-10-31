from django.urls import path
from . import views

urlpatterns = [
	path('', views.home, name='home'),
	path('equipment/', views.equipment_list, name='equipment_list'),
	path('equipment/<int:pk>/', views.equipment_detail, name='equipment_detail'),
	path('me/bookings/', views.my_bookings, name='my_bookings'),
	path('me/profile/', views.profile, name='profile'),
	path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
	path('admin/reports/', views.admin_reports, name='admin_reports'),
]
