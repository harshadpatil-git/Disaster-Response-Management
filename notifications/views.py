from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Notification

@login_required
def notification_list(request):
    """
    List user notifications. Marks all notifications as read when accessed.
    """
    notifications = request.user.notifications.all()
    # Mark all as read
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, 'notifications/list.html', {'notifications_list': notifications})

@login_required
@require_POST
def mark_as_read(request, pk):
    """
    Marks a single notification as read.
    """
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('notifications:list')))

@login_required
@require_POST
def mark_all_read(request):
    """
    Marks all notifications as read.
    """
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return HttpResponseRedirect(request.META.get('HTTP_REFERER', reverse('notifications:list')))

@login_required
def api_unread_count(request):
    """
    AJAX endpoint for header bell count updates.
    """
    count = request.user.notifications.filter(is_read=False).count()
    return JsonResponse({'unread_count': count})

@login_required
def api_recent_notifications(request):
    """
    AJAX endpoint for dropdown previews.
    """
    recent = request.user.notifications.all()[:5]
    data = []
    for n in recent:
        data.append({
            'id': n.pk,
            'title': n.title,
            'message': n.message[:60] + '...',
            'link': n.link,
            'is_read': n.is_read,
            'created_at': n.created_at.strftime('%b %d, %H:%M')
        })
    return JsonResponse({'notifications': data})
