from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponseForbidden
from django.contrib import messages

from incidents.models import Incident
from .models import RescuePlanLog, NearbyFeature
from .plan_generator import generate_plan

@login_required
def chatbot_view(request, incident_id):
    """
    Renders Rule-based interactive rescue plan chatbot.
    Available to the reporter of the incident and control room admins.
    """
    incident = get_object_or_404(Incident, pk=incident_id)
    profile = getattr(request.user, 'profile', None)
    is_admin = profile and profile.role == 'control_room_admin'
    is_reporter = incident.reported_by == request.user
    
    if not (is_admin or is_reporter):
        return HttpResponseForbidden("You are not authorized to view the rescue AI interface for this incident.")
        
    # Get previously generated plans
    past_plans = RescuePlanLog.objects.filter(incident=incident).order_by('-generated_at')
    
    return render(request, 'rescue_ai/chatbot.html', {
        'incident': incident,
        'past_plans': past_plans
    })

@login_required
def api_generate_plan(request, incident_id):
    """
    AJAX POST endpoint to compile rules and return markdown rescue checklist.
    """
    if request.method == 'POST':
        incident = get_object_or_404(Incident, pk=incident_id)
        
        # Verify access
        profile = getattr(request.user, 'profile', None)
        is_admin = profile and profile.role == 'control_room_admin'
        is_reporter = incident.reported_by == request.user
        
        if not (is_admin or is_reporter):
            return JsonResponse({'error': 'Unauthorized view permission'}, status=403)
            
        try:
            plan_data = generate_plan(incident)
            
            # Save log
            log = RescuePlanLog.objects.create(
                incident=incident,
                user=request.user,
                input_summary=plan_data['input_summary'],
                plan_text=plan_data['plan_text']
            )
            
            return JsonResponse({
                'status': 'success',
                'plan_text': plan_data['plan_text'],
                'generated_at': log.generated_at.strftime('%Y-%m-%d %H:%M')
            })
            
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
            
    return JsonResponse({'error': 'POST request required'}, status=405)
