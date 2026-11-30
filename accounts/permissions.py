from rest_framework.permissions import BasePermission


# Create Role-Based Permissions
# class IsAdmin(BasePermission):
#     def has_permission(self, request, view):
#         return(request.user.is_authenticated and request.user.role == 'admin')
class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and (
                request.user.role == 'admin'
                or request.user.is_superuser
            )
        )

class IsRecruiter(BasePermission):
    def has_permission(self, request, view):
        return (request.user.is_authenticated and request.user.role == 'recruiter')

class IsCandidate(BasePermission):
    def has_permission(self, request, view):
        return(request.user.is_authenticated and request.user.role == 'candidate')