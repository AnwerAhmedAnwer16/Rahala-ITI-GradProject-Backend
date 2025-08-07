from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    # for gerges: this one controls the edit to be restricted to the owner and anyone can read
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        