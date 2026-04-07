from .models import Notification


def notifications_processor(request):
    if request.user.is_authenticated:
        unread_count = Notification.objects.filter(recipient=request.user, is_read=False).count()
        recent = Notification.objects.filter(recipient=request.user).order_by('-created_at')[:5]
        return {'unread_notifications': unread_count, 'recent_notifications': recent}
    return {'unread_notifications': 0, 'recent_notifications': []}
