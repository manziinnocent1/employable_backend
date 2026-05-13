from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CompanyViewSet, JobSeekerProfileViewSet, SkillViewSet,
    JobPostingViewSet, ApplicationViewSet, MessageViewSet,
    NotificationViewSet, ReviewViewSet, AdminLogViewSet
)

router = DefaultRouter()
router.register(r'companies', CompanyViewSet, basename='company')
router.register(r'jobseeker-profiles', JobSeekerProfileViewSet, basename='jobseeker-profile')
router.register(r'skills', SkillViewSet, basename='skill')
router.register(r'job-postings', JobPostingViewSet, basename='job-posting')
router.register(r'applications', ApplicationViewSet, basename='application')
router.register(r'messages', MessageViewSet, basename='message')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'admin-logs', AdminLogViewSet, basename='admin-log')

app_name = 'core'

urlpatterns = [
    path('', include(router.urls)),
]
