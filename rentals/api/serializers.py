from django.contrib.auth import get_user_model
from rest_framework import serializers
from ..models import Equipment, Category, Booking
from ..tasks import send_registration_email


User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
	password = serializers.CharField(write_only=True)

	class Meta:
		model = User
		fields = ('username', 'email', 'password', 'phone', 'address')

	def create(self, validated_data):
		password = validated_data.pop('password')
		user = User(**validated_data)
		user.set_password(password)
		user.save()
		# trigger async email
		try:
			send_registration_email.delay(user.id)
		except Exception:
			pass
		return user


class CategorySerializer(serializers.ModelSerializer):
	class Meta:
		model = Category
		fields = ('id', 'name', 'slug')


class EquipmentSerializer(serializers.ModelSerializer):
	category = CategorySerializer(read_only=True)

	class Meta:
		model = Equipment
		fields = (
			'id', 'name', 'description', 'rental_price_per_day', 'is_available', 'image', 'category'
		)


class BookingCreateSerializer(serializers.ModelSerializer):
	equipment_id = serializers.PrimaryKeyRelatedField(source='equipment', queryset=Equipment.objects.all(), write_only=True)

	class Meta:
		model = Booking
		fields = ('equipment_id', 'start_date', 'end_date')

	def create(self, validated_data):
		request = self.context['request']
		booking = Booking(user=request.user, **validated_data)
		booking.save()
		return booking


class BookingListSerializer(serializers.ModelSerializer):
	equipment = EquipmentSerializer(read_only=True)

	class Meta:
		model = Booking
		fields = ('id', 'equipment', 'start_date', 'end_date', 'status', 'total_cost', 'created_at')
