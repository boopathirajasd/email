from django.contrib.auth.decorators import login_required  # Forces login
from django.core.exceptions import PermissionDenied  # Produces HTTP 403


def role_required(*allowed_roles):  # Decorator factory: @role_required('ADMIN')
    def decorator(view_function):  # Receives the view
        @login_required  # User must be logged in first
        def wrapper(request, *args, **kwargs):  # Runs instead of the view
            if request.user.role not in allowed_roles:  # Role not allowed?
                if not (request.user.is_superuser and 'ADMIN' in allowed_roles):  # Superuser may open admin pages
                    raise PermissionDenied("You are not allowed to access this page.")  # Block with 403
            return view_function(request, *args, **kwargs)  # Allowed: run the real view
        return wrapper  # Give back the protected view
    return decorator  # Give back the decorator
