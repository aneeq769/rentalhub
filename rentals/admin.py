from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Category, Equipment, Booking, Payment, AuditLog

##### 1.rentals/admin.py: Registered CustomUser using UserAdmin with extra fields displayed and in forms.
@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
	fieldsets = UserAdmin.fieldsets + (
		('Additional Info', {'fields': ('phone', 'address', 'role', 'profile_image')}),
	)
	add_fieldsets = UserAdmin.add_fieldsets + (
		('Additional Info', {'fields': ('phone', 'address', 'role', 'profile_image')}),
	)
	list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
	list_filter = ('role', 'is_staff', 'is_active')
	search_fields = ('username', 'email', 'phone')


####### 2.rentals/admin.py: Registered Category and Equipment with list displays, filters, search; Category has prepopulated slug.
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
	list_display = ('name', 'slug')
	search_fields = ('name',)
	prepopulated_fields = {"slug": ("name",)}


class BookingInline(admin.TabularInline):
	model = Booking
	extra = 0
	fields = ('user', 'start_date', 'end_date', 'status', 'total_cost')
	readonly_fields = ('total_cost',)


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
	list_display = ('name', 'category', 'rental_price_per_day', 'is_available')
	list_filter = ('category', 'is_available')
	search_fields = ('name',)
	inlines = [BookingInline]

	@admin.action(description="Mark selected equipment as available")
	def mark_available(self, request, queryset):
		updated = queryset.update(is_available=True)
		self.message_user(request, f"Marked {updated} equipment as available.")

	@admin.action(description="Mark selected equipment as unavailable")
	def mark_unavailable_action(self, request, queryset):
		updated = queryset.update(is_available=False)
		self.message_user(request, f"Marked {updated} equipment as unavailable.")

	actions = ['mark_available', 'mark_unavailable_action']


##### 3.rentals/admin.py: Registered Booking and Payment with useful list displays, filters, search.
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
	list_display = ('id', 'equipment', 'user', 'start_date', 'end_date', 'status', 'total_cost')
	list_filter = ('status', 'equipment__category')
	search_fields = ('equipment__name', 'user__username', 'user__email')
	date_hierarchy = 'start_date'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
	list_display = ('id', 'booking', 'amount', 'method', 'is_successful', 'timestamp')
	list_filter = ('method', 'is_successful')
	search_fields = ('booking__id',)

#### 4.rentals/admin.py: Read-only AuditLog admin with list/search.
@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
	list_display = ('timestamp', 'user', 'action', 'object_type', 'object_id')
	readonly_fields = ('timestamp', 'user', 'action', 'object_type', 'object_id', 'changes')
	search_fields = ('object_type', 'object_id', 'action')

	def has_add_permission(self, request):
		return False

	def has_change_permission(self, request, obj=None):
		return False

	def has_delete_permission(self, request, obj=None):
		return False

