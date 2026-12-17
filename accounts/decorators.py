from functools import wraps
from django.http import HttpResponseForbidden


def admin_required(view_func):
    """Enforce ADMIN role on protected views, returning HTTP 403 Forbidden for SALES and HR."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not getattr(request.user, 'is_admin_role', False):
            return HttpResponseForbidden("You do not have permission to access this page.")
        return view_func(request, *args, **kwargs)
    return _wrapped_view
