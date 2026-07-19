import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse, HttpResponseRedirect
from django.urls import reverse
from django.contrib.auth.models import User

from .models import VolunteerProfile
from .forms import VolunteerProfileForm, AssignVolunteerForm
from .matching import find_nearest_volunteers
from incidents.models import Incident, IncidentTimeline
from accounts.decorators import role_required
from notifications.services import get_notification_service

@role_required('volunteer', 'ngo_admin')
def volunteer_dashboard(request):
    """
    Dashboard for active volunteers to view priority queue of disasters,
    accept assignments, and coordinate rescue efforts.
    """
    # Create profile if not exists
    profile, created = VolunteerProfile.objects.get_or_create(user=request.user)
    
    # User's assigned incidents
    assigned_incidents = Incident.objects.filter(assigned_volunteers=request.user).exclude(status='resolved')
    
    # Open pending incidents
    open_incidents = Incident.objects.filter(status='pending').order_by('-priority_score')
    
    # Calculate distance to each open incident if volunteer has location
    incidents_with_distance = []
    has_location = profile.current_latitude is not None and profile.current_longitude is not None
    
    from .matching import haversine_distance
    
    for inc in open_incidents:
        distance = None
        if has_location:
            distance = round(haversine_distance(
                inc.latitude, inc.longitude,
                profile.current_latitude, profile.current_longitude
            ), 1)
        incidents_with_distance.append({
            'incident': inc,
            'distance': distance
        })
        
    # Profile update form
    if request.method == 'POST':
        form = VolunteerProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Volunteer profile updated successfully!")
            return redirect('volunteers:dashboard')
    else:
        form = VolunteerProfileForm(instance=profile)
        
    context = {
        'profile': profile,
        'assigned_incidents': assigned_incidents,
        'incidents_with_distance': incidents_with_distance,
        'form': form,
        'has_location': has_location,
    }
    return render(request, 'volunteers/dashboard.html', context)

@role_required('volunteer', 'ngo_admin')
def accept_incident(request, incident_id):
    """
    Self-assignment workflow for volunteers.
    """
    incident = get_object_or_404(Incident, pk=incident_id)
    if incident.status != 'pending':
        messages.error(request, "This incident has already been assigned or resolved.")
        return redirect('volunteers:dashboard')
        
    # Check verification status
    if not getattr(request.user.profile, 'is_verified', False):
        messages.error(request, "Your account is not verified yet. Verification is required before accepting incidents.")
        return redirect('volunteers:dashboard')
        
    # Add volunteer
    incident.assigned_volunteers.add(request.user)
    incident.status = 'assigned'
    incident.save()
    
    # Create timeline logs
    IncidentTimeline.objects.create(
        incident=incident,
        actor=request.user,
        action='Volunteer Self-Assigned',
        details=f"Volunteer {request.user.get_full_name() or request.user.username} accepted the emergency incident.",
        old_value='pending',
        new_value='assigned'
    )
    
    # Notify reporter
    notification_service = get_notification_service()
    notification_service.send(
        recipient=incident.reported_by,
        subject="Rescuer Dispatched",
        message=f"Volunteer {request.user.get_full_name() or request.user.username} has accepted your incident report and is coordinating assistance.",
        channel='console'
    )
    
    messages.success(request, "Emergency incident accepted. Thank you for your assistance!")
    return redirect('incidents:detail', pk=incident.pk)

@login_required
def update_location(request):
    """
    AJAX endpoint called periodically by volunteer dashboard GPS tracker.
    """
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            lat = float(data.get('latitude'))
            lng = float(data.get('longitude'))
            
            profile, _ = VolunteerProfile.objects.get_or_create(user=request.user)
            profile.current_latitude = lat
            profile.current_longitude = lng
            profile.save()
            
            return JsonResponse({'status': 'success', 'lat': lat, 'lng': lng})
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

@login_required
def toggle_availability(request):
    """
    AJAX endpoint to switch volunteer status on/off.
    """
    if request.method == 'POST':
        profile, _ = VolunteerProfile.objects.get_or_create(user=request.user)
        profile.is_available = not profile.is_available
        profile.save()
        return JsonResponse({
            'status': 'success', 
            'is_available': profile.is_available,
            'message': 'Availability status updated successfully.'
        })
    return JsonResponse({'status': 'error', 'message': 'Method not allowed'}, status=405)

@role_required('control_room_admin')
def assign_volunteer(request, incident_id):
    """
    Admin assigns volunteer to incident. Auto-suggests 5 nearest matches.
    """
    incident = get_object_or_404(Incident, pk=incident_id)
    nearest_suggestions = find_nearest_volunteers(incident, count=5)
    
    if request.method == 'POST':
        form = AssignVolunteerForm(request.POST)
        if form.is_valid():
            volunteer = form.cleaned_data['volunteer']
            notes = form.cleaned_data['notes']
            
            incident.assigned_volunteers.add(volunteer)
            old_status = incident.status
            incident.status = 'assigned'
            incident.save()
            
            IncidentTimeline.objects.create(
                incident=incident,
                actor=request.user,
                action='Volunteer Assigned',
                details=f"Admin assigned {volunteer.get_full_name() or volunteer.username}. Notes: {notes}",
                old_value=old_status,
                new_value='assigned'
            )
            
            # Notify volunteer
            notification_service = get_notification_service()
            notification_service.send(
                recipient=volunteer,
                subject="Emergency Assignment",
                message=f"You have been assigned to Incident #{incident.pk} ({incident.get_category_display()}) at {incident.address}. Notes: {notes}",
                channel='console'
            )
            
            # Notify reporter
            notification_service.send(
                recipient=incident.reported_by,
                subject="Volunteer Dispatched",
                message=f"Admin has dispatched Rescuer {volunteer.get_full_name() or volunteer.username} to your location.",
                channel='console'
            )
            
            messages.success(request, f"Volunteer {volunteer.username} assigned successfully.")
            return redirect('incidents:detail', pk=incident.pk)
    else:
        form = AssignVolunteerForm()
        
    context = {
        'incident': incident,
        'suggestions': nearest_suggestions,
        'form': form
    }
    return render(request, 'volunteers/assign.html', context)

@role_required('control_room_admin')
def api_suggest_volunteers(request, incident_id):
    """
    AJAX endpoint for suggested volunteers list.
    """
    incident = get_object_or_404(Incident, pk=incident_id)
    suggestions = find_nearest_volunteers(incident, count=5)
    
    data = []
    for s in suggestions:
        v = s['volunteer']
        data.append({
            'id': v.user.id,
            'name': v.user.get_full_name() or v.user.username,
            'skills': v.skills,
            'distance_km': s['distance_km'],
            'is_available': v.is_available,
            'phone': v.user.profile.phone
        })
    return JsonResponse({'suggestions': data})

@role_required('control_room_admin')
def volunteer_list(request):
    """
    Map grid list of all volunteers for control room monitoring.
    """
    volunteers = VolunteerProfile.objects.select_related('user', 'user__profile').filter(
        current_latitude__isnull=False,
        current_longitude__isnull=False
    )
    
    volunteers_data = []
    for vol in volunteers:
        volunteers_data.append({
            'username': vol.user.username,
            'name': vol.user.get_full_name() or vol.user.username,
            'role': vol.user.profile.get_role_display(),
            'skills': vol.skills,
            'is_available': vol.is_available,
            'phone': vol.user.profile.phone,
            'lat': vol.current_latitude,
            'lng': vol.current_longitude,
        })
        
    return render(request, 'volunteers/list.html', {
        'volunteers': volunteers,
        'volunteers_json': json.dumps(volunteers_data)
    })
