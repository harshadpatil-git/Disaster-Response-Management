import json
import logging
import urllib.request
import urllib.parse
from datetime import timedelta
from django.conf import settings
from django.utils import timezone

from .models import WeatherCache, WeatherAlertThreshold

logger = logging.getLogger(__name__)

OWM_BASE_URL = 'https://api.openweathermap.org/data/2.5'
CACHE_DURATION_MINUTES = 30

def fetch_weather(lat, lon, force_refresh=False):
    """
    Fetch current weather and forecast for given coordinates.
    Uses database cache to minimize external API hits.
    """
    api_key = getattr(settings, 'OPENWEATHERMAP_API_KEY', '')
    
    # Check cache first
    lat_r = round(lat, 2)
    lon_r = round(lon, 2)
    
    if not force_refresh:
        cache_cutoff = timezone.now() - timedelta(minutes=CACHE_DURATION_MINUTES)
        cached = WeatherCache.objects.filter(
            latitude=lat_r,
            longitude=lon_r,
            fetched_at__gte=cache_cutoff
        ).first()
        if cached:
            return cached.data
            
    # Mock data fallback if OWM key is missing
    if not api_key:
        logger.warning("OpenWeatherMap API Key not found. Falling back to mocked local weather forecasting.")
        mock_data = {
            'current': {
                'temp': 28.5,
                'feels_like': 31.2,
                'humidity': 75,
                'wind_speed': 12.0,  # km/h
                'description': 'scattered clouds',
                'icon': '03d',
                'rain_1h': 0.0,
            },
            'forecast': [
                {'dt': 'In 3 Hours', 'temp': 28.0, 'wind_speed': 14.0, 'rain_probability': 10.0, 'description': 'light rain', 'icon': '10d'},
                {'dt': 'In 6 Hours', 'temp': 27.5, 'wind_speed': 18.0, 'rain_probability': 45.0, 'description': 'moderate rain', 'icon': '10d'},
                {'dt': 'In 9 Hours', 'temp': 26.2, 'wind_speed': 25.0, 'rain_probability': 80.0, 'description': 'heavy intensity rain', 'icon': '09d'},
                {'dt': 'In 12 Hours', 'temp': 25.0, 'wind_speed': 22.0, 'rain_probability': 75.0, 'description': 'heavy intensity rain', 'icon': '09d'},
            ],
            'fetched_at': timezone.now().isoformat(),
            'mocked': True
        }
        return mock_data

    try:
        # 1. Fetch current weather
        curr_url = f"{OWM_BASE_URL}/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        req = urllib.request.Request(curr_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as response:
            curr_res = json.loads(response.read().decode())
            
        # 2. Fetch 5-day forecast (has 3-hour increments)
        fore_url = f"{OWM_BASE_URL}/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        req_fore = urllib.request.Request(fore_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req_fore, timeout=8) as response:
            fore_res = json.loads(response.read().decode())
            
        # Parse forecast (first 4 entries = next 12 hours)
        forecast_entries = []
        for item in fore_res.get('list', [])[:4]:
            forecast_entries.append({
                'dt': item.get('dt_txt', 'Upcoming'),
                'temp': item.get('main', {}).get('temp'),
                'wind_speed': (item.get('wind', {}).get('speed', 0) * 3.6), # m/s to km/h
                'rain_probability': (item.get('pop', 0) * 100.0), # 0-1 to percentage
                'description': item.get('weather', [{}])[0].get('description', ''),
                'icon': item.get('weather', [{}])[0].get('icon', ''),
            })
            
        weather_data = {
            'current': {
                'temp': curr_res.get('main', {}).get('temp'),
                'feels_like': curr_res.get('main', {}).get('feels_like'),
                'humidity': curr_res.get('main', {}).get('humidity'),
                'wind_speed': (curr_res.get('wind', {}).get('speed', 0) * 3.6), # m/s to km/h
                'description': curr_res.get('weather', [{}])[0].get('description', ''),
                'icon': curr_res.get('weather', [{}])[0].get('icon', ''),
                'rain_1h': curr_res.get('rain', {}).get('1h', 0.0),
            },
            'forecast': forecast_entries,
            'fetched_at': timezone.now().isoformat()
        }
        
        # Save cache
        WeatherCache.objects.update_or_create(
            latitude=lat_r,
            longitude=lon_r,
            defaults={'data': weather_data}
        )
        return weather_data

    except Exception as e:
        logger.error(f"Error calling OpenWeatherMap API: {str(e)}")
        # Fallback to local cache if exists, else return mock
        cached = WeatherCache.objects.filter(latitude=lat_r, longitude=lon_r).first()
        if cached:
            return cached.data
        return None

def check_danger_thresholds(weather_data):
    """
    Scans weather data against alert threshold settings.
    """
    if not weather_data:
        return []
        
    triggered_alerts = []
    thresholds = WeatherAlertThreshold.objects.filter(is_active=True)
    
    current = weather_data.get('current', {})
    forecast = weather_data.get('forecast', [])
    
    # Map parameters
    current_wind = current.get('wind_speed', 0.0)
    current_temp = current.get('temp', 0.0)
    max_rain_prob = max([f.get('rain_probability', 0.0) for f in forecast], default=0.0)
    
    param_map = {
        'wind_speed': current_wind,
        'temperature': current_temp,
        'rain_probability': max_rain_prob
    }
    
    for t in thresholds:
        val = param_map.get(t.parameter)
        if val is not None and t.check_crossed(val):
            triggered_alerts.append({
                'parameter': t.parameter,
                'value': round(val, 1),
                'threshold': t.threshold_value,
                'message': t.alert_message_template.format(value=round(val, 1), parameter=t.parameter.replace('_', ' '))
            })
            
    return triggered_alerts

def get_weather_for_map(lat, lon):
    """
    Gets simple weather and alerts list for mapping overlays.
    """
    data = fetch_weather(lat, lon)
    if not data:
        return {'available': False}
        
    alerts = check_danger_thresholds(data)
    return {
        'available': True,
        'temp': data['current']['temp'],
        'wind_speed': round(data['current']['wind_speed'], 1),
        'humidity': data['current']['humidity'],
        'description': data['current']['description'],
        'icon': data['current']['icon'],
        'has_danger': len(alerts) > 0,
        'alerts': alerts,
        'forecast': data['forecast'],
        'mocked': data.get('mocked', False)
    }
