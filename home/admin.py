from django.contrib import admin
from .models import Course, Payment, Enrollment, UserProfile

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'category', 'students', 'popular')
    list_filter = ('popular', 'category')
    search_fields = ('title', 'category')
    list_editable = ('price', 'popular')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'amount', 'method', 'status', 'created_at')
    list_filter = ('status', 'method')
    search_fields = ('user__username', 'trxid')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'date')
    search_fields = ('student__username', 'course__title')

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'unique_code')
    search_fields = ('user__username', 'unique_code')