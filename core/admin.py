from django.contrib import admin
from .models import (
    Company, JobSeekerProfile, Skill, JobSeekerSkill, Experience, Education,
    JobPosting, Application, Message, Notification, Review, AdminLog
)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('name', 'industry', 'location', 'is_verified', 'created_at')
    list_filter = ('is_verified', 'industry', 'created_at')
    search_fields = ('name', 'location')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(JobSeekerProfile)
class JobSeekerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'job_title', 'experience_level', 'is_open_to_opportunities', 'created_at')
    list_filter = ('experience_level', 'is_open_to_opportunities', 'created_at')
    search_fields = ('user__username', 'job_title')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    list_filter = ('category',)
    search_fields = ('name',)


@admin.register(JobSeekerSkill)
class JobSeekerSkillAdmin(admin.ModelAdmin):
    list_display = ('jobseeker', 'skill', 'proficiency_level', 'endorsements')
    list_filter = ('proficiency_level', 'added_at')
    search_fields = ('jobseeker__user__username', 'skill__name')
    readonly_fields = ('added_at',)


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('jobseeker', 'job_title', 'company_name', 'start_date', 'end_date')
    list_filter = ('start_date', 'end_date')
    search_fields = ('jobseeker__user__username', 'company_name', 'job_title')


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('jobseeker', 'degree', 'field_of_study', 'school_name', 'start_date')
    list_filter = ('start_date', 'end_date')
    search_fields = ('jobseeker__user__username', 'school_name', 'degree')


@admin.register(JobPosting)
class JobPostingAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'status', 'job_type', 'posted_at', 'applications_count')
    list_filter = ('status', 'job_type', 'remote_work', 'posted_at', 'created_at')
    search_fields = ('title', 'company__name', 'location')
    readonly_fields = ('views_count', 'applications_count', 'created_at', 'updated_at')


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('jobseeker', 'job_posting', 'status', 'applied_at', 'rating')
    list_filter = ('status', 'applied_at', 'updated_at')
    search_fields = ('jobseeker__user__username', 'job_posting__title')
    readonly_fields = ('applied_at', 'updated_at', 'viewed_at')


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'recipient', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('sender__username', 'recipient__username', 'subject')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'title', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'title')
    readonly_fields = ('created_at',)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('reviewer', 'reviewed_user', 'review_type', 'rating', 'created_at')
    list_filter = ('review_type', 'rating', 'created_at')
    search_fields = ('reviewer__username', 'reviewed_user__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(AdminLog)
class AdminLogAdmin(admin.ModelAdmin):
    list_display = ('admin', 'action_type', 'target_user', 'created_at')
    list_filter = ('action_type', 'created_at')
    search_fields = ('admin__username', 'target_user__username', 'description')
    readonly_fields = ('created_at',)
