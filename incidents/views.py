import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from datetime import timedelta

from .models import Incident, IncidentTimeline
from .forms import IncidentReportForm, IncidentStatusUpdateForm
from .priority import update_incident_priority
from accounts.decorators import role_required
from notifications.services import get_notification_service

@login_required
def report_incident(request):
    """
    Citizen reports a disaster incident. Handles browser geolocation and manual placement.
    Includes simple hourly rate limiting (max 5 incidents/hour per user).
    """
    # Rate limit check
    one_hour_ago = timezone.now() - timedelta(hours=1)
    recent_reports_count = Incident.objects.filter(
        reported_by=request.user, 
        created_at__gte=one_hour_ago
    ).count()
    
    if recent_reports_count >= 5:
        messages.error(request, "Rate limit exceeded. You can report a maximum of 5 incidents per hour.")
        return redirect('incidents:my_incidents')
        
    if request.method == 'POST':
        form = IncidentReportForm(request.POST, request.FILES)
        if form.is_valid():
            incident = form.save(commit=False)
            incident.reported_by = request.user
            incident.save()
            
            # Initial priority calculation
            update_incident_priority(incident)
            
            # Create audit timeline entry
            IncidentTimeline.objects.create(
                incident=incident,
                actor=request.user,
                action='Incident Reported',
                details='Citizen submitted the emergency report.',
                new_value='pending'
            )
            
            # Notify reporter in-app
            notification_service = get_notification_service()
            notification_service.send_in_app(
                user=request.user,
                title="Incident Reported",
                message=f"Your report for a {incident.get_category_display()} has been registered.",
                link=reverse('incidents:detail', kwargs={'pk': incident.pk})
            )
            
            messages.success(request, "Incident reported successfully!")
            return redirect('incidents:detail', pk=incident.pk)
    else:
        form = IncidentReportForm()
    return render(request, 'incidents/report.html', {'form': form})

@login_required
def incident_list(request):
    """
    List view of incidents with status, category and priority filters.
    """
    incidents = Incident.objects.select_related('reported_by').all()
    
    category = request.GET.get('category')
    status = request.GET.get('status')
    priority = request.GET.get('priority')
    
    if category:
        incidents = incidents.filter(category=category)
    if status:
        incidents = incidents.filter(status=status)
    if priority:
        if priority == 'high':
            incidents = incidents.filter(priority_score__gte=70)
        elif priority == 'medium':
            incidents = incidents.filter(priority_score__gte=40, priority_score__lt=70)
        elif priority == 'low':
            incidents = incidents.filter(priority_score__lt=40)
            
    categories = Incident.CATEGORY_CHOICES
    statuses = Incident.STATUS_CHOICES
    
    context = {
        'incidents': incidents,
        'categories': categories,
        'statuses': statuses,
        'selected_category': category,
        'selected_status': status,
        'selected_priority': priority,
    }
    return render(request, 'incidents/list.html', context)

@login_required
def incident_detail(request, pk):
    """
    Detailed incident status tracker, showing timeline, maps, status updates.
    """
    incident = get_object_or_404(Incident.objects.select_related('reported_by'), pk=pk)
    timeline = incident.timeline_entries.select_related('actor').all()
    
    # Check if user is authorized to view
    profile = getattr(request.user, 'profile', None)
    is_admin = profile and profile.role == 'control_room_admin'
    is_volunteer = profile and profile.role in ['volunteer', 'ngo_admin']
    is_reporter = incident.reported_by == request.user
    
    if not (is_admin or is_volunteer or is_reporter):
        messages.error(request, "Access denied. You can only view your own reported incidents or incidents you are assigned to coordinate.")
        return redirect('core:home')
        
    status_form = IncidentStatusUpdateForm(initial={'status': incident.status})
    
    # Check if this volunteer is assigned
    is_assigned = incident.assigned_volunteers.filter(id=request.user.id).exists()
    
    context = {
        'incident': incident,
        'timeline': timeline,
        'status_form': status_form,
        'is_admin': is_admin,
        'is_volunteer': is_volunteer,
        'is_assigned': is_assigned,
        'is_reporter': is_reporter,
    }
    return render(request, 'incidents/detail.html', context)

@login_required
def my_incidents(request):
    """
    Citizen dashboard displaying only their reported incidents.
    """
    incidents = Incident.objects.filter(reported_by=request.user)
    return render(request, 'incidents/my_incidents.html', {'incidents': incidents})

@login_required
def update_incident_status(request, pk):
    """
    Updates incident status, logs timeline, notifies citizen.
    Accessible to assigned volunteers or control room admins.
    """
    incident = get_object_or_404(Incident, pk=pk)
    profile = getattr(request.user, 'profile', None)
    
    is_admin = profile and profile.role == 'control_room_admin'
    is_assigned = incident.assigned_volunteers.filter(id=request.user.id).exists()
    
    if not (is_admin or is_assigned):
        messages.error(request, "Unauthorized view permission.")
        return redirect('incidents:detail', pk=pk)
        
    if request.method == 'POST':
        form = IncidentStatusUpdateForm(request.POST)
        if form.is_valid():
            old_status = incident.status
            new_status = form.cleaned_data['status']
            notes = form.cleaned_data['notes']
            
            incident.status = new_status
            if new_status == 'resolved':
                incident.resolved_at = timezone.now()
            else:
                incident.resolved_at = None
                
            incident.save()
            
            # Recalculate priority based on age / update status
            update_incident_priority(incident)
            
            # Create audit timeline
            IncidentTimeline.objects.create(
                incident=incident,
                actor=request.user,
                action='Status Updated',
                details=notes or f"Status changed from {old_status} to {new_status}.",
                old_value=old_status,
                new_value=new_status
            )
            
            # Notify reporter
            notification_service = get_notification_service()
            notification_service.send(
                recipient=incident.reported_by,
                subject=f"Incident Status Update",
                message=f"Incident #{incident.pk} status updated to {new_status.upper()}. Notes: {notes or 'None'}",
                channel='console'
            )
            
            messages.success(request, f"Incident status updated to {new_status}.")
    return redirect('incidents:detail', pk=pk)

def live_map(request):
    """
    Public interactive incident visualization dashboard.
    """
    return render(request, 'incidents/live_map.html')

def api_incidents_geojson(request):
    """
    AJAX endpoint for Leaflet live incidents layer (active incidents only).
    """
    active_incidents = Incident.objects.exclude(status='resolved').select_related('reported_by')
    features = []
    
    for inc in active_incidents:
        features.append({
            'type': 'Feature',
            'id': inc.pk,
            'properties': {
                'id': inc.pk,
                'category': inc.get_category_display(),
                'category_raw': inc.category,
                'description': inc.description[:120],
                'people_affected': inc.people_affected,
                'status': inc.get_status_display(),
                'status_raw': inc.status,
                'priority_score': inc.priority_score,
                'priority_level': inc.priority_level,
                'created_at': inc.created_at.strftime('%Y-%m-%d %H:%M'),
                'detail_url': reverse('incidents:detail', kwargs={'pk': inc.pk})
            },
            'geometry': {
                'type': 'Point',
                'coordinates': [inc.longitude, inc.latitude]
            }
        })
        
    return JsonResponse({'type': 'FeatureCollection', 'features': features})

@login_required
def api_incident_status(request, pk):
    """
    AJAX status polling endpoint for dynamic citizen interface checks.
    """
    incident = get_object_or_404(Incident, pk=pk)
    # Ensure checking user is reporter or admin
    if incident.reported_by != request.user and request.user.profile.role != 'control_room_admin':
        return JsonResponse({'error': 'Unauthorized'}, status=403)
        
    return JsonResponse({
        'id': incident.pk,
        'status': incident.status,
        'status_display': incident.get_status_display(),
        'priority_score': incident.priority_score,
        'priority_level': incident.priority_level,
        'resolved': incident.status == 'resolved'
    })
