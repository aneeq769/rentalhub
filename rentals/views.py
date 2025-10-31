from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Equipment, Category, Booking


@cache_page(60 * 5)
def home(request):
	latest = Equipment.objects.select_related('category').order_by('-id')[:8]
	return render(request, 'home.html', {'latest_equipment': latest})


@cache_page(60 * 5)
def equipment_list(request):
	qs = Equipment.objects.select_related('category').all()
	category = request.GET.get('category')
	search = request.GET.get('search')
	if category:
		qs = qs.filter(category__slug=category)
	if search:
		qs = qs.filter(name__icontains=search)
	paginator = Paginator(qs.order_by('name'), 12)
	page_number = request.GET.get('page')
	page_obj = paginator.get_page(page_number)
	categories = Category.objects.all()
	return render(request, 'equipment_list.html', {'page_obj': page_obj, 'categories': categories, 'current_category': category, 'search': search})


def equipment_detail(request, pk: int):
	eq = get_object_or_404(Equipment.objects.select_related('category'), pk=pk)
	return render(request, 'equipment_detail.html', {'equipment': eq})


@login_required
def my_bookings(request):
	qs = Booking.objects.select_related('equipment', 'equipment__category').filter(user=request.user).order_by('-created_at')
	paginator = Paginator(qs, 10)
	page_number = request.GET.get('page')
	page_obj = paginator.get_page(page_number)
	return render(request, 'my_bookings.html', {'page_obj': page_obj})


@login_required
def profile(request):
	return render(request, 'profile.html', {})


@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def admin_dashboard(request):
	stats = {
		'equipment_count': Equipment.objects.count(),
		'booking_count': Booking.objects.count(),
	}
	return render(request, 'admin_dashboard.html', stats)


@user_passes_test(lambda u: u.is_staff or u.is_superuser)
def admin_reports(request):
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

	return render(request, 'admin_reports.html', {
		'monthly_revenue': monthly_revenue,
		'top_equipment': top_equipment_data,
		'category_breakdown': list(category_counts),
	})
