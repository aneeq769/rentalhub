from datetime import date, timedelta
from django.test import TestCase
from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework.test import APIClient
from .models import CustomUser, Category, Equipment, Booking


class BookingOverlapTests(TestCase):
	def setUp(self):
		self.user = CustomUser.objects.create_user(username='u1', password='pass')
		self.cat = Category.objects.create(name='Tools')
		self.eq = Equipment.objects.create(name='Drill', category=self.cat, rental_price_per_day=10)

	def test_prevent_overlap_bookings(self):
		Booking.objects.create(
			user=self.user,
			equipment=self.eq,
			start_date=date.today(),
			end_date=date.today() + timedelta(days=2),
		)
		with self.assertRaises(ValidationError):
			b2 = Booking(
				user=self.user,
				equipment=self.eq,
				start_date=date.today() + timedelta(days=1),
				end_date=date.today() + timedelta(days=3),
			)
			b2.full_clean()


class EquipmentAvailabilitySignalTests(TestCase):
	def setUp(self):
		self.user = CustomUser.objects.create_user(username='u2', password='pass')
		self.cat = Category.objects.create(name='Cameras')
		self.eq = Equipment.objects.create(name='Canon', category=self.cat, rental_price_per_day=20)
		self.booking = Booking.objects.create(
			user=self.user,
			equipment=self.eq,
			start_date=date.today(),
			end_date=date.today() + timedelta(days=1),
		)

	def test_availability_on_status_change(self):
		self.assertTrue(self.eq.is_available)
		self.booking.status = Booking.Status.APPROVED
		self.booking.save()
		self.eq.refresh_from_db()
		self.assertFalse(self.eq.is_available)
		self.booking.status = Booking.Status.RETURNED
		self.booking.save()
		self.eq.refresh_from_db()
		self.assertTrue(self.eq.is_available)


class ApiEndpointTests(TestCase):
	def setUp(self):
		self.client = APIClient()
		self.cat = Category.objects.create(name='Audio')
		self.eq = Equipment.objects.create(name='Speaker', category=self.cat, rental_price_per_day=15)

	def _register_and_login(self):
		# Register
		res = self.client.post('/api/register/', {
			'username': 'apiuser',
			'email': 'api@ex.com',
			'password': 'pass12345',
			'phone': '1',
			'address': 'addr'
		}, format='json')
		self.assertEqual(res.status_code, 201)
		# Login
		res = self.client.post('/api/login/', {
			'username': 'apiuser',
			'password': 'pass12345'
		}, format='json')
		self.assertEqual(res.status_code, 200)
		token = res.data['access']
		self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

	def test_create_booking_and_list_my_bookings(self):
		self._register_and_login()
		# Create booking
		res = self.client.post('/api/bookings/', {
			'equipment_id': self.eq.id,
			'start_date': str(date.today()),
			'end_date': str(date.today() + timedelta(days=2)),
		}, format='json')
		self.assertEqual(res.status_code, 201)
		# My bookings
		res = self.client.get('/api/bookings/my/')
		self.assertEqual(res.status_code, 200)
		self.assertGreaterEqual(len(res.data['results']), 1)
