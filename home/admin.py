from django.contrib import admin
from .models import SitePage, Course, Enrollment, Instructor, Module, Quiz, Assignment


@admin.register(SitePage)
class SitePageAdmin(admin.ModelAdmin):
    list_display = ('title', 'slug')
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'slug')
    list_per_page = 20


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'is_active', 'created_at')
    search_fields = ('name', 'email')
    list_filter = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    # Only using 'title' and 'key' because the other fields don't exist in your Course model
    list_display = ('title', 'key')
    search_fields = ('title', 'key')
    list_per_page = 20


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student_name', 'student_email', 'course', 'enrolled_at', 'completed')
    search_fields = ('student_name', 'student_email', 'course__title')
    list_filter = ('completed',)
    date_hierarchy = 'enrolled_at'
    list_per_page = 20


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'status')
    list_filter = ('course', 'status')
    search_fields = ('title', 'course__title')
    list_per_page = 20


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'status')
    list_filter = ('course', 'status')
    search_fields = ('title', 'course__title')
    list_per_page = 20


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'status')
    list_filter = ('course', 'status')
    search_fields = ('title', 'course__title')
    list_per_page = 20