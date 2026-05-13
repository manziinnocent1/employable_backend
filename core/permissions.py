from rest_framework import permissions


class IsJobseeker(permissions.BasePermission):
    """Permission check for jobseeker users"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'jobseeker'


class IsEmployer(permissions.BasePermission):
    """Permission check for employer users"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'employer'


class IsAdmin(permissions.BasePermission):
    """Permission check for admin users"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'admin'


class IsJobseekerOrReadOnly(permissions.BasePermission):
    """Allow jobseekers to create/edit their own profile, others can read"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.role == 'jobseeker'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user == request.user


class IsEmployerOrReadOnly(permissions.BasePermission):
    """Allow employers to create/edit job postings, others can read"""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.is_authenticated and request.user.role == 'employer'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.company.employer == request.user


class IsOwnUserOrAdmin(permissions.BasePermission):
    """Allow users to view/edit their own data or admins to edit anyone's"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return obj == request.user or request.user.role == 'admin'


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Allow owners to edit, everyone else can read"""
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.user == request.user or request.user.role == 'admin'
