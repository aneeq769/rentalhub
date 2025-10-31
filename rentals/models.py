from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.text import slugify
from django.core.exceptions import ValidationError
from django.utils import timezone
from decimal import Decimal

####### 1.rentals/models.py: Implemented CustomUser extending AbstractUser with fields: phone, address, role (choices: admin/customer), profile_image. Added readable __str__.
class CustomUser(AbstractUser):
	class Roles(models.TextChoices):
		ADMIN = 'admin', 'Admin'
		CUSTOMER = 'customer', 'Customer'

	phone = models.CharField(max_length=20, blank=True)
	address = models.TextField(blank=True)
	role = models.CharField(max_length=20, choices=Roles.choices, default=Roles.CUSTOMER)
	profile_image = models.ImageField(upload_to='profiles/', blank=True, null=True)

	def __str__(self) -> str:
		return f"{self.username} ({self.role})"
#########

##### 2.rentals/models.py: Added Category (name, description, slug) and Equipment (name, category, description, rental_price_per_day, is_available, image) with mark_unavailable().
class Category(models.Model):
	name = models.CharField(max_length=100, unique=True)
	description = models.TextField(blank=True)
	slug = models.SlugField(max_length=120, unique=True, blank=True)

	def save(self, *args, **kwargs):
		if not self.slug:
			self.slug = slugify(self.name)
		super().save(*args, **kwargs)

	def __str__(self) -> str:
		return self.name

class Equipment(models.Model):
	name = models.CharField(max_length=150)
	category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='equipment')
	description = models.TextField(blank=True)
	rental_price_per_day = models.DecimalField(max_digits=10, decimal_places=2)
	is_available = models.BooleanField(default=True)
	image = models.ImageField(upload_to='equipment/', blank=True, null=True)

	def mark_unavailable(self):
		if self.is_available:
			self.is_available = False
			self.save(update_fields=['is_available'])

	def __str__(self) -> str:
		return self.name

##### 3.Booking: fields user, equipment, start_date, end_date, total_cost, status, timestamps; validates date order; prevents overlapping active bookings for the same equipment; computes cost on save (inclusive days, 10% off if days > 7).Payment: fields booking, amount, method, timestamp, is_successful.
class Booking(models.Model):
	class Status(models.TextChoices):
		PENDING = 'pending', 'Pending'
		APPROVED = 'approved', 'Approved'
		RETURNED = 'returned', 'Returned'
		CANCELLED = 'cancelled', 'Cancelled'

	user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='bookings')
	equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, related_name='bookings')
	start_date = models.DateField()
	end_date = models.DateField()
	total_cost = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'))
	status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		indexes = [
			models.Index(fields=['equipment', 'start_date', 'end_date']),
		]

	def clean(self):
		if self.end_date < self.start_date:
			raise ValidationError('End date cannot be before start date.')

		# Prevent overlap for same equipment when booking is active (not cancelled/returned)
		active_statuses = [self.Status.PENDING, self.Status.APPROVED]
		qs = Booking.objects.filter(
			equipment=self.equipment,
			status__in=active_statuses,
			start_date__lte=self.end_date,
			end_date__gte=self.start_date,
		)
		if self.pk:
			qs = qs.exclude(pk=self.pk)
		if qs.exists():
			raise ValidationError('This equipment is already booked for the selected dates.')

	def _calculate_days(self) -> int:
		# Inclusive day count
		return (self.end_date - self.start_date).days + 1

	def _calculate_total(self) -> Decimal:
		days = self._calculate_days()
		price = self.equipment.rental_price_per_day
		subtotal = price * Decimal(days)
		# Apply 10% discount for rentals > 7 days
		if days > 7:
			return (subtotal * Decimal('0.90')).quantize(Decimal('0.01'))
		return subtotal.quantize(Decimal('0.01'))

	def save(self, *args, **kwargs):
		self.full_clean()
		self.total_cost = self._calculate_total()
		super().save(*args, **kwargs)

	def __str__(self) -> str:
		return f"Booking #{self.pk or 'new'} - {self.equipment} for {self.user}"


class Payment(models.Model):
	class Method(models.TextChoices):
		CARD = 'card', 'Card'
		CASH = 'cash', 'Cash'
		TRANSFER = 'transfer', 'Bank Transfer'

	booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='payments')
	amount = models.DecimalField(max_digits=12, decimal_places=2)
	method = models.CharField(max_length=20, choices=Method.choices)
	timestamp = models.DateTimeField(auto_now_add=True)
	is_successful = models.BooleanField(default=False)

	def __str__(self) -> str:
		return f"Payment {self.method} - {self.amount} ({'OK' if self.is_successful else 'FAIL'})"

#### 4.rentals/models.py: Added AuditLog model: user, action, object_type, object_id, timestamp, changes JSON.
class AuditLog(models.Model):
	user = models.ForeignKey('rentals.CustomUser', on_delete=models.SET_NULL, null=True, blank=True)
	action = models.CharField(max_length=50)
	object_type = models.CharField(max_length=100)
	object_id = models.CharField(max_length=100)
	timestamp = models.DateTimeField(auto_now_add=True)
	changes = models.JSONField(default=dict, blank=True)

	class Meta:
		ordering = ['-timestamp']

	def __str__(self) -> str:
		return f"{self.action} {self.object_type}({self.object_id})"

