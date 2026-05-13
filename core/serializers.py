from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Company, JobSeekerProfile, Skill, JobSeekerSkill, Experience, Education,
    JobPosting, Application, Message, Notification, Review, AdminLog
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Basic user serializer"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'phone_number', 'role']
        read_only_fields = ['id']


class SkillSerializer(serializers.ModelSerializer):
    """Serializer for skills"""
    class Meta:
        model = Skill
        fields = ['id', 'name', 'category']


class JobSeekerSkillSerializer(serializers.ModelSerializer):
    """Serializer for jobseeker skills with endorsements"""
    skill_name = serializers.CharField(source='skill.name', read_only=True)
    
    class Meta:
        model = JobSeekerSkill
        fields = ['id', 'skill', 'skill_name', 'proficiency_level', 'endorsements', 'added_at']
        read_only_fields = ['id', 'endorsements', 'added_at']


class ExperienceSerializer(serializers.ModelSerializer):
    """Serializer for work experience"""
    class Meta:
        model = Experience
        fields = ['id', 'company_name', 'job_title', 'description', 'start_date', 'end_date', 'is_current']
        read_only_fields = ['id']


class EducationSerializer(serializers.ModelSerializer):
    """Serializer for education"""
    class Meta:
        model = Education
        fields = ['id', 'school_name', 'degree', 'field_of_study', 'start_date', 'end_date', 'description', 'grade']
        read_only_fields = ['id']


class JobSeekerProfileSerializer(serializers.ModelSerializer):
    """Serializer for jobseeker profile with nested data"""
    user = UserSerializer(read_only=True)
    skills = JobSeekerSkillSerializer(many=True, read_only=True)
    experiences = ExperienceSerializer(many=True, read_only=True)
    education = EducationSerializer(many=True, read_only=True)

    class Meta:
        model = JobSeekerProfile
        fields = [
            'id', 'user', 'bio', 'profile_picture', 'resume', 'headline',
            'job_title', 'experience_level', 'expected_salary_min', 'expected_salary_max',
            'availability', 'is_open_to_opportunities', 'skills', 'experiences', 'education',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class CompanySerializer(serializers.ModelSerializer):
    """Serializer for company profiles"""
    employer = UserSerializer(read_only=True)
    job_postings_count = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = [
            'id', 'employer', 'name', 'description', 'industry', 'website', 'location',
            'logo', 'employees_count', 'established_year', 'is_verified', 'job_postings_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'employer', 'is_verified', 'created_at', 'updated_at']

    def get_job_postings_count(self, obj):
        return obj.job_postings.filter(status='active').count()


class JobPostingListSerializer(serializers.ModelSerializer):
    """Simplified serializer for job listing"""
    company_name = serializers.CharField(source='company.name', read_only=True)
    applications_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = JobPosting
        fields = [
            'id', 'company_name', 'title', 'location', 'job_type', 'remote_work',
            'experience_level', 'salary_min', 'salary_max', 'currency',
            'views_count', 'applications_count', 'posted_at', 'deadline'
        ]


class JobPostingDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for job posting"""
    company = CompanySerializer(read_only=True)

    class Meta:
        model = JobPosting
        fields = [
            'id', 'company', 'title', 'description', 'requirements', 'benefits',
            'location', 'job_type', 'remote_work', 'salary_min', 'salary_max', 'currency',
            'experience_level', 'status', 'created_at', 'updated_at', 'posted_at',
            'closed_at', 'deadline', 'views_count', 'applications_count'
        ]
        read_only_fields = ['id', 'company', 'views_count', 'applications_count', 'created_at', 'updated_at']


class ApplicationListSerializer(serializers.ModelSerializer):
    """Serializer for application list view"""
    job_title = serializers.CharField(source='job_posting.title', read_only=True)
    company_name = serializers.CharField(source='job_posting.company.name', read_only=True)
    jobseeker_name = serializers.CharField(source='jobseeker.user.get_full_name', read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'job_title', 'company_name', 'jobseeker_name', 'status',
            'applied_at', 'updated_at', 'rating', 'viewed_at'
        ]


class ApplicationDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for application"""
    job_posting = JobPostingDetailSerializer(read_only=True)
    jobseeker_profile = JobSeekerProfileSerializer(source='jobseeker', read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'jobseeker_profile', 'job_posting', 'status', 'cover_letter',
            'applied_at', 'updated_at', 'viewed_at', 'rating', 'notes'
        ]
        read_only_fields = ['id', 'jobseeker_profile', 'job_posting', 'applied_at', 'updated_at']


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for messages"""
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    recipient_name = serializers.CharField(source='recipient.get_full_name', read_only=True)

    class Meta:
        model = Message
        fields = [
            'id', 'sender', 'sender_name', 'recipient', 'recipient_name',
            'subject', 'content', 'is_read', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'sender', 'sender_name', 'recipient_name', 'created_at', 'updated_at']


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for notifications"""
    class Meta:
        model = Notification
        fields = [
            'id', 'notification_type', 'title', 'description', 'is_read',
            'created_at', 'related_object_id'
        ]
        read_only_fields = ['id', 'created_at']


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for reviews"""
    reviewer_name = serializers.CharField(source='reviewer.get_full_name', read_only=True)
    reviewed_user_name = serializers.CharField(source='reviewed_user.get_full_name', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'reviewer', 'reviewer_name', 'reviewed_user', 'reviewed_user_name',
            'review_type', 'rating', 'comment', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'reviewer_name', 'reviewed_user_name', 'created_at', 'updated_at']


class AdminLogSerializer(serializers.ModelSerializer):
    """Serializer for admin activity logs"""
    admin_name = serializers.CharField(source='admin.get_full_name', read_only=True)
    target_user_name = serializers.CharField(source='target_user.get_full_name', read_only=True)

    class Meta:
        model = AdminLog
        fields = [
            'id', 'admin', 'admin_name', 'action_type', 'target_user', 'target_user_name',
            'description', 'created_at'
        ]
        read_only_fields = ['id', 'admin_name', 'target_user_name', 'created_at']
