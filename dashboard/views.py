import csv
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.models import User
from django.db.models import Avg, Sum, Count
from django.utils import timezone
from datetime import timedelta

from incidents.models import Incident
from volunteers.models import VolunteerProfile
from resources.models import ResourceDispatch, ResourceInventory
from accounts.models import Profile
from accounts.decorators import role_required
from volunteers.matching import haversine_distance
from notifications.services import get_notification_service
from .forms import BroadcastAlertForm

@role_required('control_room_admin')
def control_room(request):
    """
    Admin control room dashboard view.
    """
    active_incidents = Incident.objects.exclude(status='resolved')
    recent_incidents = Incident.objects.all()[:10]
    
    # Counts
    pending = Incident.objects.filter(status='pending').count()
    assigned = Incident.objects.filter(status='assigned').count()
    en_route = Incident.objects.filter(status='en_route').count()
    on_site = Incident.objects.filter(status='on_site').count()
    resolved = Incident.objects.filter(status='resolved').count()
    
    volunteers_avail = VolunteerProfile.objects.filter(is_available=True).count()
    
    context = {
        'pending_count': pending,
        'assigned_count': assigned,
        'en_route_count': en_route,
        'on_site_count': on_site,
        'resolved_count': resolved,
        'volunteers_count': volunteers_avail,
        'recent_incidents': recent_incidents,
        'active_incidents_count': active_incidents.count()
    }
    return render(request, 'dashboard/control_room.html', context)

@role_required('control_room_admin')
def analytics(request):
    """
    Renders Chart.js analytics statistics.
    """
    # Incident categories counts
    category_counts = Incident.objects.values('category').annotate(count=Count('id'))
    category_data = {item['category']: item['count'] for item in category_counts}
    
    # Incident statuses counts
    status_counts = Incident.objects.values('status').annotate(count=Count('id'))
    status_data = {item['status']: item['count'] for item in status_counts}
    
    # Avg response time
    avg_response = Incident.objects.filter(status='resolved', resolved_at__isnull=False).aggregate(
        avg_time=Avg('resolved_at' - 'created_at') # Note: this syntax requires database-specific handling
    )
    # Let's calculate manually to prevent database difference errors:
    resolved_incidents = Incident.objects.filter(status='resolved', resolved_at__isnull=False)
    total_hours = 0
    for inc in resolved_incidents:
        diff = inc.resolved_at - inc.created_at
        total_hours += diff.total_seconds() / 3600.0
    avg_hours = round(total_hours / max(1, resolved_incidents.count()), 1)
    
    # Resolution over time (last 7 days)
    days_data = []
    labels = []
    today = timezone.now().date()
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        labels.append(day.strftime('%b %d'))
        count = Incident.objects.filter(status='resolved', resolved_at__date=day).count()
        days_data.append(count)
        
    context = {
        'category_json': json.dumps(category_data),
        'status_json': json.dumps(status_data),
        'avg_response_hours': avg_hours,
        'days_labels': json.dumps(labels),
        'days_data': json.dumps(days_data),
    }
    return render(request, 'dashboard/analytics.html', context)

def public_transparency(request):
    """
    Public aggregation view (no authentication required).
    """
    total_resolved = Incident.objects.filter(status='resolved').count()
    total_volunteers = VolunteerProfile.objects.count()
    
    # Dispatched goods sum
    total_dispatched = ResourceDispatch.objects.aggregate(total=Sum('quantity_dispatched'))['total'] or 0
    
    # Calculate avg response time
    resolved_incidents = Incident.objects.filter(status='resolved', resolved_at__isnull=False)
    total_hours = 0
    for inc in resolved_incidents:
        diff = inc.resolved_at - inc.created_at
        total_hours += diff.total_seconds() / 3600.0
    avg_hours = round(total_hours / max(1, resolved_incidents.count()), 1)
    
    # Incident categories counts for charting
    category_counts = Incident.objects.values('category').annotate(count=Count('id'))
    category_data = {item['category']: item['count'] for item in category_counts}
    
    context = {
        'total_resolved': total_resolved,
        'total_volunteers': total_volunteers,
        'total_dispatched': total_dispatched,
        'avg_response_hours': avg_hours,
        'category_json': json.dumps(category_data)
    }
    return render(request, 'dashboard/public_transparency.html', context)

@role_required('control_room_admin')
def export_csv(request):
    """
    Export all incidents database table to CSV file download format.
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="relief_care_incidents.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Incident ID', 'Category', 'Description', 'People Affected', 
        'Status', 'Priority Score', 'Latitude', 'Longitude', 
        'Address', 'Reporter', 'Created At', 'Resolved At'
    ])
    
    incidents = Incident.objects.select_related('reported_by').all()
    for inc in incidents:
        writer.writerow([
            inc.pk, inc.get_category_display(), inc.description, inc.people_affected,
            inc.get_status_display(), inc.priority_score, inc.latitude, inc.longitude,
            inc.address, inc.reported_by.username, inc.created_at, inc.resolved_at or 'Unresolved'
        ])
        
    return response

@role_required('control_room_admin')
def broadcast_alert(request):
    """
    Broadcast severe notifications warning to citizens within mapping radius coordinates.
    """
    if request.method == 'POST':
        form = BroadcastAlertForm(request.POST)
        if form.is_valid():
            msg = form.cleaned_data['message']
            lat = form.cleaned_data['center_latitude']
            lng = form.cleaned_data['center_longitude']
            rad = form.cleaned_data['radius_km']
            
            # Find citizens within radius range coordinates
            citizens = Profile.objects.filter(
                role='citizen',
                home_latitude__isnull=False,
                home_longitude__isnull=False
            ).select_related('user')
            
            alert_count = 0
            notification_service = get_notification_service()
            
            for citizen in citizens:
                dist = haversine_distance(lat, lng, citizen.home_latitude, citizen.home_longitude)
                if dist <= rad:
                    notification_service.send(
                        recipient=citizen.user,
                        subject="🚨 Control Room Broadcast Warning Alert",
                        message=msg,
                        channel='sms'
                    )
                    alert_count += 1
                    
            messages.success(request, f"Broadcast alert sent successfully to {alert_count} citizens within a {rad}km radius.")
            return redirect('dashboard:control_room')
    else:
        form = BroadcastAlertForm()
        
    return render(request, 'dashboard/broadcast.html', {'form': form})

@role_required('control_room_admin')
def api_dashboard_stats(request):
    """
    AJAX endpoint: updates dashboard stats cards and lists dynamically.
    """
    pending = Incident.objects.filter(status='pending').count()
    assigned = Incident.objects.filter(status='assigned').count()
    resolved = Incident.objects.filter(status='resolved').count()
    volunteers_avail = VolunteerProfile.objects.filter(is_available=True).count()
    
    recent_list = []
    for inc in Incident.objects.all()[:5]:
        recent_list.append({
            'id': inc.pk,
            'category': inc.get_category_display(),
            'priority': inc.priority_score,
            'status': inc.status,
            'status_display': inc.get_status_display(),
            'created_at': inc.created_at.strftime('%H:%M')
        })
        
    return JsonResponse({
        'pending': pending,
        'assigned': assigned,
        'resolved': resolved,
        'volunteers': volunteers_avail,
        'recent_incidents': recent_list
    })

@role_required('control_room_admin')
def api_live_map_data(request):
    """
    AJAX endpoint: returns geojson markers for both active incidents and volunteers.
    """
    incidents = Incident.objects.exclude(status='resolved')
    volunteers = VolunteerProfile.objects.filter(
        current_latitude__isnull=False,
        current_longitude__isnull=False
    ).select_related('user')
    
    inc_features = []
    for inc in incidents:
        inc_features.append({
            'type': 'Feature',
            'properties': {
                'type': 'incident',
                'id': inc.pk,
                'category': inc.get_category_display(),
                'status': inc.get_status_display(),
                'status_raw': inc.status,
                'priority_level': inc.priority_level,
                'priority_score': inc.priority_score,
                'detail_url': reverse('incidents:detail', kwargs={'pk': inc.pk})
            },
            'geometry': {
                'type': 'Point',
                'coordinates': [inc.longitude, inc.latitude]
            }
        })
        
    vol_features = []
    for vol in volunteers:
        vol_features.append({
            'type': 'Feature',
            'properties': {
                'type': 'volunteer',
                'name': vol.user.get_full_name() or vol.user.username,
                'is_available': vol.is_available,
                'skills': vol.skills,
                'phone': vol.user.profile.phone,
            },
            'geometry': {
                'type': 'Point',
                'coordinates': [vol.current_longitude, vol.current_latitude]
            }
        })
        
    return JsonResponse({
        'incidents': {'type': 'FeatureCollection', 'features': inc_features},
        'volunteers': {'type': 'FeatureCollection', 'features': vol_features}
    })
