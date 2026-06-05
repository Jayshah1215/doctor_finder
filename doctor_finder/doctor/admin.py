from django.contrib import admin
from .models import Specialty, Doctor, Appointment, Payment

class AppointmentInline(admin.TabularInline):
    model = Appointment
    extra = 0
    fields = ('patient', 'date', 'time', 'status')
    readonly_fields = ('patient', 'date', 'time')

class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    fields = ('user', 'amount', 'paytm_txn_id', 'status', 'created_at')
    readonly_fields = ('user', 'amount', 'paytm_txn_id', 'created_at')

@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ('name', 'description')
    search_fields = ('name',)

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    # Custom fields display in list view
    list_display = ('get_full_name', 'specialty', 'consultation_fee', 'availability_hours', 'rating', 'is_active')
    
    # Custom filters for managing doctor info easily
    list_filter = ('specialty', 'is_active', 'rating')
    
    # Search functionality
    search_fields = ('user__first_name', 'user__last_name', 'user__email', 'specialty__name', 'clinic_address')
    
    # Custom fields division (fieldsets)
    fieldsets = (
        ('Personal Info', {
            'fields': ('user', 'phone', 'profile_picture')
        }),
        ('Professional Details', {
            'fields': ('specialty', 'bio', 'consultation_fee', 'availability_hours', 'rating')
        }),
        ('Location Settings', {
            'fields': ('clinic_address', 'latitude', 'longitude'),
            'description': 'Specify coordinates for displaying the doctor on Google Maps.'
        }),
        ('Status', {
            'fields': ('is_active',),
        }),
    )

    # Adding related models inlines
    inlines = [AppointmentInline]

    def get_full_name(self, obj):
        return f"Dr. {obj.user.first_name} {obj.user.last_name}"
    get_full_name.short_description = 'Doctor Name'
    get_full_name.admin_order_field = 'user__first_name'

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'date', 'time', 'status')
    list_filter = ('status', 'date')
    search_fields = ('patient__username', 'doctor__user__first_name', 'doctor__user__last_name')
    inlines = [PaymentInline]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('paytm_txn_id', 'user', 'amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('paytm_txn_id', 'user__username')
    readonly_fields = ('created_at',)
