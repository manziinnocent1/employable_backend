from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.pagination import PageNumberPagination
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import timedelta

from .models import (
    Company, JobSeekerProfile, Skill, JobSeekerSkill, Experience, Education,
    JobPosting, Application, Message, Notification, Review, AdminLog
)
from .serializers import (
    CompanySerializer, JobSeekerProfileSerializer, SkillSerializer, JobSeekerSkillSerializer,
    ExperienceSerializer, EducationSerializer, JobPostingListSerializer, JobPostingDetailSerializer,
    ApplicationListSerializer, ApplicationDetailSerializer, MessageSerializer, NotificationSerializer,
    ReviewSerializer, AdminLogSerializer
)
from .permissions import (
    IsJobseeker, IsEmployer, IsAdmin, IsJobseekerOrReadOnly,
    IsEmployerOrReadOnly, IsOwnUserOrAdmin, IsOwnerOrReadOnly
)


class StandardResultsSetPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class CompanyViewSet(viewsets.ModelViewSet):
    """ViewSet for company profiles"""
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsEmployerOrReadOnly]
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'industry', 'location']
    ordering_fields = ['created_at', 'name']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        """Create company and link to current user"""
        serializer.save(employer=self.request.user)

    @action(detail=True, methods=['get'])
    def job_postings(self, request, pk=None):
        """Get all active job postings for this company"""
        company = self.get_object()
        jobs = company.job_postings.filter(status='active')
        serializer = JobPostingListSerializer(jobs, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def statistics(self, request, pk=None):
        """Get company statistics"""
        company = self.get_object()
        stats = {
            'total_job_postings': company.job_postings.count(),
            'active_postings': company.job_postings.filter(status='active').count(),
            'total_applications': Application.objects.filter(
                job_posting__company=company
            ).count(),
            'total_views': company.job_postings.aggregate(Count('views_count'))['views_count__count']
        }
        return Response(stats)


class JobSeekerProfileViewSet(viewsets.ModelViewSet):
    """ViewSet for jobseeker profiles"""
    queryset = JobSeekerProfile.objects.all()
    serializer_class = JobSeekerProfileSerializer
    permission_classes = [IsAuthenticatedOrReadOnly, IsJobseekerOrReadOnly]
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['user__first_name', 'user__last_name', 'headline', 'job_title']
    ordering_fields = ['created_at', 'user__first_name']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        """Create profile for current user"""
        if not JobSeekerProfile.objects.filter(user=self.request.user).exists():
            serializer.save(user=self.request.user)

    @action(detail=True, methods=['get'])
    def applications(self, request, pk=None):
        """Get all applications from this jobseeker"""
        profile = self.get_object()
        applications = profile.applications.all()
        serializer = ApplicationListSerializer(applications, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def endorse_skill(self, request, pk=None):
        """Endorse a skill of this jobseeker"""
        profile = self.get_object()
        skill_id = request.data.get('skill_id')
        
        try:
            skill_relation = JobSeekerSkill.objects.get(id=skill_id, jobseeker=profile)
            skill_relation.endorsements += 1
            skill_relation.save()
            return Response({'status': 'skill endorsed', 'endorsements': skill_relation.endorsements})
        except JobSeekerSkill.DoesNotExist:
            return Response({'error': 'Skill not found'}, status=status.HTTP_404_NOT_FOUND)


class SkillViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing skills"""
    queryset = Skill.objects.all()
    serializer_class = SkillSerializer
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'category']


class JobPostingViewSet(viewsets.ModelViewSet):
    """ViewSet for job postings"""
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'description', 'company__name', 'location']
    ordering_fields = ['created_at', 'deadline', 'salary_max']
    ordering = ['-posted_at']
    permission_classes = [IsAuthenticatedOrReadOnly, IsEmployerOrReadOnly]

    def get_queryset(self):
        """Filter based on user role and status"""
        if self.request.user.is_authenticated and self.request.user.role == 'employer':
            return JobPosting.objects.filter(company__employer=self.request.user)
        return JobPosting.objects.filter(status='active')

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return JobPostingDetailSerializer
        return JobPostingListSerializer

    def perform_create(self, serializer):
        """Create job posting for employer's company"""
        company = Company.objects.get(employer=self.request.user)
        serializer.save(company=company)

    def perform_update(self, serializer):
        """Update posting and mark as posted if status changes to active"""
        instance = serializer.save()
        if instance.status == 'active' and not instance.posted_at:
            instance.posted_at = timezone.now()
            instance.save()

    @action(detail=True, methods=['get'])
    def applications(self, request, pk=None):
        """Get all applications for this job posting"""
        job = self.get_object()
        applications = job.applications.all().order_by('-applied_at')
        serializer = ApplicationListSerializer(applications, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def view_increment(self, request, pk=None):
        """Increment view count"""
        job = self.get_object()
        job.views_count += 1
        job.save()
        return Response({'views_count': job.views_count})

    @action(detail=False, methods=['get'])
    def by_location(self, request):
        """Filter jobs by location"""
        location = request.query_params.get('location')
        if location:
            jobs = self.get_queryset().filter(location__icontains=location)
            serializer = self.get_serializer(jobs, many=True)
            return Response(serializer.data)
        return Response({'error': 'Location parameter required'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def by_remote_work(self, request):
        """Filter jobs by remote work type"""
        remote_type = request.query_params.get('remote_work')
        if remote_type:
            jobs = self.get_queryset().filter(remote_work=remote_type)
            serializer = self.get_serializer(jobs, many=True)
            return Response(serializer.data)
        return Response({'error': 'Remote work type required'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending job postings"""
        seven_days_ago = timezone.now() - timedelta(days=7)
        trending = self.get_queryset().filter(
            posted_at__gte=seven_days_ago
        ).order_by('-views_count')[:10]
        serializer = self.get_serializer(trending, many=True)
        return Response(serializer.data)


class ApplicationViewSet(viewsets.ModelViewSet):
    """ViewSet for job applications"""
    pagination_class = StandardResultsSetPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    ordering_fields = ['applied_at', 'updated_at']
    ordering = ['-applied_at']
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Return applications based on user role"""
        user = self.request.user
        if user.role == 'jobseeker':
            return Application.objects.filter(jobseeker__user=user)
        elif user.role == 'employer':
            return Application.objects.filter(job_posting__company__employer=user)
        elif user.role == 'admin':
            return Application.objects.all()
        return Application.objects.none()

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ApplicationDetailSerializer
        return ApplicationListSerializer

    def perform_create(self, serializer):
        """Create application for jobseeker"""
        try:
            jobseeker = JobSeekerProfile.objects.get(user=self.request.user)
            serializer.save(jobseeker=jobseeker)
        except JobSeekerProfile.DoesNotExist:
            return Response(
                {'error': 'Jobseeker profile not found'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=True, methods=['patch'])
    def update_status(self, request, pk=None):
        """Update application status"""
        application = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Application.STATUS_CHOICES):
            return Response({'error': 'Invalid status'}, status=status.HTTP_400_BAD_REQUEST)
        
        application.status = new_status
        if new_status == 'viewed':
            application.viewed_at = timezone.now()
        application.save()
        
        # Create notification
        if new_status != 'applied':
            Notification.objects.create(
                user=application.jobseeker.user,
                notification_type='status_change',
                title=f'Application Status Updated',
                description=f'Your application for {application.job_posting.title} is now {new_status}',
                related_object_id=application.id
            )
        
        return Response(ApplicationDetailSerializer(application).data)

    @action(detail=True, methods=['post'])
    def rate_application(self, request, pk=None):
        """Rate an application"""
        application = self.get_object()
        rating = request.data.get('rating')
        
        if rating not in range(1, 6):
            return Response({'error': 'Rating must be between 1 and 5'}, status=status.HTTP_400_BAD_REQUEST)
        
        application.rating = rating
        application.save()
        return Response({'status': 'Application rated', 'rating': rating})

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Get application statistics"""
        user = self.request.user
        applications = self.get_queryset()
        
        stats = {
            'total_applications': applications.count(),
            'applied': applications.filter(status='applied').count(),
            'shortlisted': applications.filter(status='shortlisted').count(),
            'rejected': applications.filter(status='rejected').count(),
            'offered': applications.filter(status='offered').count(),
        }
        return Response(stats)


class MessageViewSet(viewsets.ModelViewSet):
    """ViewSet for messaging"""
    serializer_class = MessageSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [IsAuthenticated]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return messages for current user"""
        user = self.request.user
        return Message.objects.filter(Q(sender=user) | Q(recipient=user))

    def perform_create(self, serializer):
        """Send message from current user"""
        serializer.save(sender=self.request.user)

    @action(detail=False, methods=['get'])
    def unread(self, request):
        """Get unread messages"""
        unread = Message.objects.filter(recipient=request.user, is_read=False)
        serializer = self.get_serializer(unread, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark message as read"""
        message = self.get_object()
        message.is_read = True
        message.save()
        return Response({'status': 'Message marked as read'})

    @action(detail=False, methods=['get'])
    def conversation(self, request):
        """Get conversation with specific user"""
        user_id = request.query_params.get('user_id')
        if user_id:
            messages = Message.objects.filter(
                Q(sender_id=request.user.id, recipient_id=user_id) |
                Q(sender_id=user_id, recipient_id=request.user.id)
            ).order_by('created_at')
            serializer = self.get_serializer(messages, many=True)
            return Response(serializer.data)
        return Response({'error': 'user_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)


class NotificationViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for notifications"""
    serializer_class = NotificationSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [IsAuthenticated]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return notifications for current user"""
        return Notification.objects.filter(user=self.request.user)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Mark notification as read"""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({'status': 'Notification marked as read'})

    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Mark all notifications as read"""
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({'status': 'All notifications marked as read'})

    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """Get count of unread notifications"""
        count = Notification.objects.filter(user=request.user, is_read=False).count()
        return Response({'unread_count': count})


class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for reviews"""
    serializer_class = ReviewSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [IsAuthenticated]
    ordering_fields = ['created_at', 'rating']
    ordering = ['-created_at']

    def get_queryset(self):
        """Return reviews for current user or all if admin"""
        if self.request.user.role == 'admin':
            return Review.objects.all()
        return Review.objects.filter(reviewed_user=self.request.user)

    def perform_create(self, serializer):
        """Create review from current user"""
        serializer.save(reviewer=self.request.user)

    @action(detail=False, methods=['get'])
    def user_reviews(self, request):
        """Get all reviews for a specific user"""
        user_id = request.query_params.get('user_id')
        if user_id:
            reviews = Review.objects.filter(reviewed_user_id=user_id)
            serializer = self.get_serializer(reviews, many=True)
            return Response(serializer.data)
        return Response({'error': 'user_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def user_rating(self, request):
        """Get average rating for a user"""
        user_id = request.query_params.get('user_id')
        if user_id:
            avg_rating = Review.objects.filter(reviewed_user_id=user_id).aggregate(Avg('rating'))
            return Response(avg_rating)
        return Response({'error': 'user_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)


class AdminLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for admin activity logs - admin only"""
    queryset = AdminLog.objects.all()
    serializer_class = AdminLogSerializer
    pagination_class = StandardResultsSetPagination
    permission_classes = [IsAuthenticated, IsAdmin]
    ordering_fields = ['created_at']
    ordering = ['-created_at']

    @action(detail=False, methods=['get'])
    def admin_actions(self, request):
        """Get actions by specific admin"""
        admin_id = request.query_params.get('admin_id')
        if admin_id:
            logs = AdminLog.objects.filter(admin_id=admin_id)
            serializer = self.get_serializer(logs, many=True)
            return Response(serializer.data)
        return Response({'error': 'admin_id parameter required'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def recent_actions(self, request):
        """Get recent admin actions"""
        limit = int(request.query_params.get('limit', 10))
        logs = AdminLog.objects.all()[:limit]
        serializer = self.get_serializer(logs, many=True)
        return Response(serializer.data)

