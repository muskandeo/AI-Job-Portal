from django.contrib import admin
from .models import User, Job, Resume, Application


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'company', 'is_staff')
    list_filter = ('role',)
    search_fields = ('username', 'email', 'company')


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'recruiter', 'location', 'job_type', 'is_active', 'posted_at')
    list_filter = ('job_type', 'is_active')
    search_fields = ('title', 'company', 'required_skills')


@admin.register(Resume)
class ResumeAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'experience_years', 'education', 'uploaded_at')
    search_fields = ('candidate__username', 'skills')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('candidate', 'job', 'match_score', 'status', 'applied_at')
    list_filter = ('status',)
    search_fields = ('candidate__username', 'job__title')
