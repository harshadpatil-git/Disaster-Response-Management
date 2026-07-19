from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

def role_required(*roles):
    """
    Decorator that checks if the logged-in user has one of the specified roles.
    Usage: @role_required('citizen', 'volunteer')
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if hasattr(request.user, 'profile') and request.user.profile.role in roles:
                return view_func(request, *args, **kwargs)
            messages.error(request, 'You do not have permission to access this page.')
            return redirect('core:home')
        return wrapper
    return decorator

class RoleRequiredMixin:
    """
    CBV mixin that checks if the logged-in user has one of the specified roles.
    """
    allowed_roles = []

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('accounts:login')
        if hasattr(request.user, 'profile') and request.user.profile.role in self.allowed_roles:
            return super().dispatch(request, *args, **kwargs)
        messages.error(request, 'You do not have permission to access this page.')
        return redirect('core:home')
