from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, EquipmentListView, BookingCreateView, MyBookingsListView, ApproveBookingView, ReportsSummaryView

urlpatterns = [
	path('register/', RegisterView.as_view(), name='api-register'),
	path('login/', TokenObtainPairView.as_view(), name='api-login'),
	path('token/refresh/', TokenRefreshView.as_view(), name='api-token-refresh'),
	path('equipment/', EquipmentListView.as_view(), name='api-equipment-list'),

	path('bookings/', BookingCreateView.as_view(), name='api-booking-create'),
	path('bookings/my/', MyBookingsListView.as_view(), name='api-bookings-my'),
	path('bookings/<int:pk>/approve/', ApproveBookingView.as_view(), name='api-booking-approve'),

	path('reports/summary/', ReportsSummaryView.as_view(), name='api-reports-summary'),
]
