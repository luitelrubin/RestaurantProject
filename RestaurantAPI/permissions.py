from rest_framework import permissions


class IsManager(permissions.BasePermission):
    def has_permission(self, request, views):
        return request.user and request.user.groups.filter(name="Manager").exists()
