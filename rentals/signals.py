from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Booking, Equipment, AuditLog

#### 4.rentals/signals.py:On booking status change: approved → equipment unavailable; returned/cancelled → available. Generic post_save/post_delete to log create/update/delete for models in rentals (excluding AuditLog).
@receiver(pre_save, sender=Booking)
def set_equipment_availability_on_status_change(sender, instance: Booking, **kwargs):
	if not instance.pk:
		return
	try:
		previous = Booking.objects.get(pk=instance.pk)
	except Booking.DoesNotExist:
		return
	# If status changes, adjust availability
	if previous.status != instance.status:
		if instance.status == Booking.Status.APPROVED:
			if instance.equipment.is_available:
				instance.equipment.is_available = False
				instance.equipment.save(update_fields=['is_available'])
		elif instance.status in [Booking.Status.RETURNED, Booking.Status.CANCELLED]:
			if not instance.equipment.is_available:
				instance.equipment.is_available = True
				instance.equipment.save(update_fields=['is_available'])


# Generic audit logging for create/update
@receiver(post_save)
def create_update_audit_log(sender, instance, created, **kwargs):
	app_label = getattr(sender._meta, 'app_label', '')
	# Only log our app models
	if app_label != 'rentals':
		return
	# Avoid recursive logging on AuditLog itself
	if sender is AuditLog:
		return
	action = 'create' if created else 'update'
	object_type = sender.__name__
	object_id = str(getattr(instance, 'pk', ''))
	changes = {}
	if hasattr(instance, 'status'):
		changes['status'] = getattr(instance, 'status')
	AuditLog.objects.create(
		user=getattr(instance, 'user', None),
		action=action,
		object_type=object_type,
		object_id=object_id,
		changes=changes,
	)


@receiver(post_delete)
def delete_audit_log(sender, instance, **kwargs):
	app_label = getattr(sender._meta, 'app_label', '')
	if app_label != 'rentals' or sender is AuditLog:
		return
	object_type = sender.__name__
	object_id = str(getattr(instance, 'pk', ''))
	AuditLog.objects.create(
		user=getattr(instance, 'user', None),
		action='delete',
		object_type=object_type,
		object_id=object_id,
		changes={},
	)
