from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone

User = get_user_model()


class Company(models.Model):
    """Model for employer company profiles"""
    employer = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company')
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    industry = models.CharField(max_length=100)
    website = models.URLField(blank=True, null=True)
    location = models.CharField(max_length=255)
    logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)
    employees_count = models.CharField(
        max_length=50,
        choices=[
            ('1-50', '1-50'),
            ('51-200', '51-200'),
            ('201-500', '201-500'),
            ('500+', '500+'),
        ]
    )
    established_year = models.IntegerField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Companies"

    def __str__(self):
        return self.name


class JobSeekerProfile(models.Model):
    """Model for jobseeker profiles with resume and skills"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='jobseeker_profile')
    bio = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    resume = models.FileField(upload_to='resumes/')
    headline = models.CharField(max_length=255, blank=True)
    
    # Career preferences
    job_title = models.CharField(max_length=100, blank=True)
    experience_level = models.CharField(
        max_length=20,
        choices=[
            ('entry', 'Entry Level'),
            ('mid', 'Mid Level'),
            ('senior', 'Senior'),
            ('lead', 'Lead/Manager'),
        ],
        default='entry'
    )
    expected_salary_min = models.IntegerField(blank=True, null=True)
    expected_salary_max = models.IntegerField(blank=True, null=True)
    availability = models.CharField(
        max_length=20,
        choices=[
            ('available', 'Immediately Available'),
            ('notice', '2 Weeks Notice'),
            ('month', '1 Month Notice'),
            ('flexible', 'Flexible'),
        ],
        default='available'
    )
    
    is_open_to_opportunities = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.first_name} {self.user.last_name}"


class Skill(models.Model):
    """Model for storing skills with endorsements"""
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class JobSeekerSkill(models.Model):
    """Junction model for jobseeker skills with endorsement count"""
    jobseeker = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='skills')
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    proficiency_level = models.CharField(
        max_length=20,
        choices=[
            ('beginner', 'Beginner'),
            ('intermediate', 'Intermediate'),
            ('advanced', 'Advanced'),
            ('expert', 'Expert'),
        ]
    )
    endorsements = models.IntegerField(default=0)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('jobseeker', 'skill')

    def __str__(self):
        return f"{self.jobseeker.user.username} - {self.skill.name}"


class Experience(models.Model):
    """Model for jobseeker work experience"""
    jobseeker = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='experiences')
    company_name = models.CharField(max_length=255)
    job_title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.job_title} at {self.company_name}"


class Education(models.Model):
    """Model for jobseeker education"""
    jobseeker = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='education')
    school_name = models.CharField(max_length=255)
    degree = models.CharField(max_length=100)
    field_of_study = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True)
    grade = models.CharField(max_length=10, blank=True)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.degree} in {self.field_of_study}"


class JobPosting(models.Model):
    """Model for job postings by employers"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('closed', 'Closed'),
        ('expired', 'Expired'),
    ]
    
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='job_postings')
    title = models.CharField(max_length=255)
    description = models.TextField()
    requirements = models.TextField()
    benefits = models.TextField(blank=True)
    
    # Job details
    location = models.CharField(max_length=255)
    job_type = models.CharField(
        max_length=20,
        choices=[
            ('full-time', 'Full-time'),
            ('part-time', 'Part-time'),
            ('contract', 'Contract'),
            ('temporary', 'Temporary'),
            ('internship', 'Internship'),
        ]
    )
    remote_work = models.CharField(
        max_length=20,
        choices=[
            ('on-site', 'On-site'),
            ('remote', 'Remote'),
            ('hybrid', 'Hybrid'),
        ],
        default='on-site'
    )
    
    # Compensation
    salary_min = models.IntegerField(blank=True, null=True)
    salary_max = models.IntegerField(blank=True, null=True)
    currency = models.CharField(max_length=10, default='USD')
    
    # Experience level
    experience_level = models.CharField(
        max_length=20,
        choices=[
            ('entry', 'Entry Level'),
            ('mid', 'Mid Level'),
            ('senior', 'Senior'),
        ]
    )
    
    # Status and dates
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    posted_at = models.DateTimeField(blank=True, null=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    deadline = models.DateTimeField()
    
    # Stats
    views_count = models.IntegerField(default=0)
    applications_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'status']),
            models.Index(fields=['status', '-created_at']),
        ]

    def __str__(self):
        return f"{self.title} at {self.company.name}"


class Application(models.Model):
    """Model for job applications"""
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('viewed', 'Viewed'),
        ('shortlisted', 'Shortlisted'),
        ('rejected', 'Rejected'),
        ('offered', 'Offered'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]
    
    jobseeker = models.ForeignKey(JobSeekerProfile, on_delete=models.CASCADE, related_name='applications')
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    
    cover_letter = models.TextField(blank=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Tracking
    viewed_at = models.DateTimeField(blank=True, null=True)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], blank=True, null=True)
    notes = models.TextField(blank=True)

    class Meta:
        unique_together = ('jobseeker', 'job_posting')
        ordering = ['-applied_at']
        indexes = [
            models.Index(fields=['jobseeker', 'status']),
            models.Index(fields=['job_posting', 'status']),
        ]

    def __str__(self):
        return f"{self.jobseeker.user.username} applied for {self.job_posting.title}"


class Message(models.Model):
    """Model for messaging between jobseekers and employers"""
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    subject = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['recipient', 'is_read']),
        ]

    def __str__(self):
        return f"Message from {self.sender.username} to {self.recipient.username}"


class Notification(models.Model):
    """Model for system notifications"""
    NOTIFICATION_TYPES = [
        ('application', 'Application Received'),
        ('message', 'New Message'),
        ('status_change', 'Application Status Changed'),
        ('job_match', 'Job Match'),
        ('profile', 'Profile Update Reminder'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=255)
    description = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    related_object_id = models.IntegerField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_read']),
        ]

    def __str__(self):
        return f"{self.title} for {self.user.username}"


class Review(models.Model):
    """Model for ratings and reviews"""
    REVIEW_TYPES = [
        ('employer', 'Employer Review'),
        ('jobseeker', 'Jobseeker Review'),
    ]
    
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_given')
    reviewed_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews_received')
    review_type = models.CharField(max_length=20, choices=REVIEW_TYPES)
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('reviewer', 'reviewed_user')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['reviewed_user', 'rating']),
        ]

    def __str__(self):
        return f"Review by {self.reviewer.username} for {self.reviewed_user.username}"


class AdminLog(models.Model):
    """Model for tracking admin actions for audit trail"""
    ACTION_TYPES = [
        ('user_verified', 'User Verified'),
        ('user_suspended', 'User Suspended'),
        ('user_deleted', 'User Deleted'),
        ('job_removed', 'Job Removed'),
        ('content_flagged', 'Content Flagged'),
    ]
    
    admin = models.ForeignKey(User, on_delete=models.PROTECT, related_name='admin_logs')
    action_type = models.CharField(max_length=50, choices=ACTION_TYPES)
    target_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='actions_on_user')
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['admin', 'created_at']),
        ]

    def __str__(self):
        return f"{self.action_type} by {self.admin.username}"
