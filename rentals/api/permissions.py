from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsAdminOrOwner(BasePermission):
	def has_permission(self, request, view):
		# Allow if admin staff or superuser
		if request.user and request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
			return True
		# For creation/listing own, let authenticated pass; object-level will restrict
		return request.user and request.user.is_authenticated

	def has_object_permission(self, request, view, obj):
		if request.user and (request.user.is_staff or request.user.is_superuser):
			return True
		owner = getattr(obj, 'user', None)
		return owner == request.user
