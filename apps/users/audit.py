from apps.users.models import AuditLog


def _get_client_ip(request):
    if request is None:
        return None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def log_action(user, action, entity_type, entity_id=None,
               request=None, details=None):
    user_agent = None
    if request:
        user_agent = request.META.get('HTTP_USER_AGENT', '')[:200]

    AuditLog.objects.create(
        user=user,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        ip_address=_get_client_ip(request),
        details={
            **(details or {}),
            'user_agent': user_agent,
        },
    )
