from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from rest_framework import generics, permissions, filters, status
from rest_framework.response import Response
from rest_framework.views import APIView
from ..models import Equipment, Booking, Category
from .serializers import RegisterSerializer, EquipmentSerializer, BookingCreateSerializer, BookingListSerializer
from .permissions import IsAdminOrOwner
from ..tasks import send_booking_approval_email


class RegisterView(generics.CreateAPIView):
	permission_classes = [permissions.AllowAny]
	serializer_class = RegisterSerializer


@method_decorator(cache_page(60 * 5), name='dispatch')
class EquipmentListView(generics.ListAPIView):
	permission_classes = [permissions.AllowAny]
	serializer_class = EquipmentSerializer
	filter_backends = [filters.SearchFilter]
	search_fields = ['name', 'description']

	def get_queryset(self):
		qs = Equipment.objects.select_related('category').all()
		category = self.request.query_params.get('category')
		available = self.request.query_params.get('available')
		if category:
			qs = qs.filter(category__slug=category)
		if available is not None:
			if available.lower() in ('1', 'true', 'yes'):
				qs = qs.filter(is_available=True)
			elif available.lower() in ('0', 'false', 'no'):
				qs = qs.filter(is_available=False)
		return qs.order_by('name')


class BookingCreateView(generics.CreateAPIView):
	permission_classes = [permissions.IsAuthenticated]
	serializer_class = BookingCreateSerializer


class MyBookingsListView(generics.ListAPIView):
	permission_classes = [permissions.IsAuthenticated, IsAdminOrOwner]
	serializer_class = BookingListSerializer

	def get_queryset(self):
		return Booking.objects.select_related('equipment', 'equipment__category').filter(user=self.request.user).order_by('-created_at')


class ApproveBookingView(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def patch(self, request, pk):
		if not (request.user.is_staff or request.user.is_superuser):
			return Response({"detail": "Admin only."}, status=status.HTTP_403_FORBIDDEN)
		try:
			booking = Booking.objects.get(pk=pk)
		except Booking.DoesNotExist:
			return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
		booking.status = Booking.Status.APPROVED
		booking.save()
		try:
			send_booking_approval_email.delay(booking.id)
		except Exception:
			pass
		return Response(BookingListSerializer(booking).data)


class ReportsSummaryView(APIView):
	permission_classes = [permissions.IsAuthenticated]

	def get(self, request):
		if not (request.user.is_staff or request.user.is_superuser):
			return Response({"detail": "Admin only."}, status=status.HTTP_403_FORBIDDEN)
		# Monthly revenue (last 12 months)
		now = timezone.now()
		monthly_revenue = []
		for i in range(12):
			month_start = (now - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
			next_month = (month_start + timedelta(days=32)).replace(day=1)
			total = Booking.objects.filter(
				status__in=[Booking.Status.APPROVED, Booking.Status.RETURNED],
				created_at__gte=month_start,
				created_at__lt=next_month,
			).aggregate(total=Sum('total_cost'))['total'] or 0
			monthly_revenue.append({
				'month': month_start.strftime('%Y-%m'),
				'revenue': float(total),
			})
		monthly_revenue.reverse()

		# Top 5 rented equipment
		top_equipment = Equipment.objects.annotate(
			booking_count=Count('bookings', filter=Q(bookings__status__in=[Booking.Status.APPROVED, Booking.Status.RETURNED]))
		).order_by('-booking_count')[:5]
		top_equipment_data = [
			{'id': eq.id, 'name': eq.name, 'booking_count': eq.booking_count}
			for eq in top_equipment
		]

		# Booking count by category
		category_counts = Category.objects.annotate(
			booking_count=Count('equipment__bookings', filter=Q(equipment__bookings__status__in=[Booking.Status.APPROVED, Booking.Status.RETURNED]))
		).values('id', 'name', 'booking_count').order_by('-booking_count')

		return Response({
			'monthly_revenue': monthly_revenue,
			'top_equipment': top_equipment_data,
			'category_breakdown': list(category_counts),
		})
