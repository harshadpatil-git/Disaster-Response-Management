import math
from .models import VolunteerProfile

def haversine_distance(lat1, lon1, lat2, lon2):
    """
    Calculate the great-circle distance between two points on Earth using the Haversine formula.
    Returns distance in kilometers.
    """
    R = 6371.0  # Earth's radius in kilometers
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = math.sin(delta_phi / 2.0)**2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2.0)**2
        
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    distance = R * c
    return distance

def find_nearest_volunteers(incident, count=5):
    """
    Find the N nearest available volunteers with matching skills.
    Returns: list of dicts: [{'volunteer': VolunteerProfile, 'distance_km': float}, ...]
    """
    # Map incident categories to relevant skills
    CATEGORY_SKILL_MAP = {
        'medical': ['medical', 'counseling'],
        'fire': ['firefighting', 'rescue'],
        'flood': ['rescue', 'logistics', 'transport'],
        'earthquake': ['rescue', 'medical', 'logistics'],
        'building_collapse': ['rescue', 'medical'],
        'cyclone': ['rescue', 'logistics', 'transport'],
        'other': ['rescue', 'logistics'],
    }
    
    required_skills = CATEGORY_SKILL_MAP.get(incident.category, ['rescue'])
    
    # Filter available volunteers with location set
    available_vols = VolunteerProfile.objects.filter(
        is_available=True,
        current_latitude__isnull=False,
        current_longitude__isnull=False
    ).select_related('user', 'user__profile')
    
    matched_volunteers = []
    
    for vol in available_vols:
        # Check if volunteer has at least one matching skill tag
        vol_skills = vol.skills if isinstance(vol.skills, list) else []
        has_skill = any(skill in vol_skills for skill in required_skills)
        
        if has_skill:
            dist = haversine_distance(
                incident.latitude, incident.longitude,
                vol.current_latitude, vol.current_longitude
            )
            matched_volunteers.append({
                'volunteer': vol,
                'distance_km': round(dist, 1)
            })
            
    # Sort by distance (ascending)
    matched_volunteers.sort(key=lambda x: x['distance_km'])
    
    return matched_volunteers[:count]
