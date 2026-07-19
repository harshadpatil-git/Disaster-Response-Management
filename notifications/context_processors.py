def unread_notification_count(request):
    """
    Returns the count of unread in-app notifications for the logged-in user.
    """
    if request.user.is_authenticated:
        count = request.user.notifications.filter(is_read=False).count()
        return {'unread_notification_count': count}
    return {'unread_notification_count': 0}
