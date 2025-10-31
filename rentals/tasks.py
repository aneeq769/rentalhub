from datetime import timedelta
from django.utils import timezone
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from celery import shared_task
from .models import Booking

User = get_user_model()


@shared_task
def auto_cancel_stale_pending_bookings():
	cutoff = timezone.now() - timedelta(hours=24)
	stale = Booking.objects.filter(status=Booking.Status.PENDING, created_at__lt=cutoff)
	count = stale.update(status=Booking.Status.CANCELLED)
	return count


@shared_task
def send_end_date_reminders():
	target_date = (timezone.now() + timedelta(days=1)).date()
	bookings = Booking.objects.select_related('user', 'equipment').filter(
		status=Booking.Status.APPROVED,
		end_date=target_date,
	)
	sent = 0
	for booking in bookings:
		subject = f"Reminder: {booking.equipment.name} due {booking.end_date}"
		message = (
			f"Hello {booking.user.username},\n\n"
			f"This is a reminder that your booking for '{booking.equipment.name}' ends on {booking.end_date}.\n"
			"Please ensure timely return.\n\n"
			"Thanks,\nRentalHub"
		)
		if booking.user.email:
			send_mail(subject, message, None, [booking.user.email], fail_silently=True)
			sent += 1
	return sent


@shared_task
def send_registration_email(user_id: int):
	try:
		user = User.objects.get(pk=user_id)
	except User.DoesNotExist:
		return 0
	if not user.email:
		return 0
	subject = "Welcome to RentalHub"
	message = (
		f"Hello {user.username},\n\n"
		"Your account has been created successfully.\n"
		"We're excited to have you onboard!\n\n"
		"Thanks,\nRentalHub"
	)
	send_mail(subject, message, None, [user.email], fail_silently=True)
	return 1


@shared_task
def send_booking_approval_email(booking_id: int):
	try:
		booking = Booking.objects.select_related('user', 'equipment').get(pk=booking_id)
	except Booking.DoesNotExist:
		return 0
	if not booking.user.email:
		return 0
	subject = f"Booking Approved: {booking.equipment.name}"
	message = (
		f"Hello {booking.user.username},\n\n"
		f"Your booking for '{booking.equipment.name}' from {booking.start_date} to {booking.end_date} has been approved.\n"
		f"Total cost: {booking.total_cost}.\n\n"
		"Thanks,\nRentalHub"
	)
	send_mail(subject, message, None, [booking.user.email], fail_silently=True)
	return 1
