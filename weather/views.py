from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse

from .services import get_weather_for_map, check_danger_thresholds, fetch_weather

@login_required
def weather_map(request):
    """
    Renders Leaflet map interface overlays for real-time weather analytics.
    """
    return render(request, 'weather/map.html')

@login_required
def api_weather(request):
    """
    AJAX endpoint: fetches weather metrics for mapping overlays.
    """
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    
    if not lat or not lng:
        return JsonResponse({'error': 'Coordinates parameters required'}, status=400)
        
    try:
        lat = float(lat)
        lng = float(lng)
        data = get_weather_for_map(lat, lng)
        return JsonResponse(data)
    except ValueError:
        return JsonResponse({'error': 'Invalid coordinates coordinates format'}, status=400)

@login_required
def api_weather_alerts(request):
    """
    AJAX endpoint: evaluates danger levels based on threshold rules.
    """
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    
    if not lat or not lng:
        return JsonResponse({'error': 'Coordinates required'}, status=400)
        
    try:
        lat = float(lat)
        lng = float(lng)
        weather_data = fetch_weather(lat, lng)
        alerts = check_danger_thresholds(weather_data)
        return JsonResponse({'alerts': alerts})
    except ValueError:
        return JsonResponse({'error': 'Invalid format'}, status=400)
