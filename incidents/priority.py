import math
from django.utils import timezone

# Category severity weights (1-10 scale)
CATEGORY_WEIGHTS = {
    'earthquake': 10,
    'building_collapse': 9,
    'cyclone': 8,
    'flood': 8,
    'fire': 8,
    'medical': 7,
    'other': 5,
}

def calculate_priority(incident):
    """
    Calculate and return the priority score (0-100) for an incident.
    Formula: Priority Score = (Category Weight * 0.4 + People Affected Score * 0.3 + Time Elapsed Score * 0.3) * 10
    
    Category Weight (0-10): Derived from CATEGORY_WEIGHTS.
    People Affected Score (0-10): min(log2(people_affected + 1) * 2, 10).
    Time Elapsed Score (0-10): min(hours_since_report * 0.5, 10).
    """
    # 1. Category severity weight
    category_score = CATEGORY_WEIGHTS.get(incident.category, 5)
    
    # 2. People affected (logarithmic scale)
    people_score = min(math.log2(incident.people_affected + 1) * 2, 10)
    
    # 3. Time elapsed since report (escalate older incidents)
    time_elapsed = timezone.now() - incident.created_at
    hours_elapsed = time_elapsed.total_seconds() / 3600.0
    time_score = min(hours_elapsed * 0.5, 10)
    
    # Weighted combination
    raw_score = (category_score * 0.4) + (people_score * 0.3) + (time_score * 0.3)
    
    # Scale to 0-100
    priority_score = round(raw_score * 10, 1)
    
    return min(priority_score, 100.0)

def update_incident_priority(incident):
    """
    Re-evaluate and save the incident priority.
    """
    incident.priority_score = calculate_priority(incident)
    incident.save(update_fields=['priority_score'])
    return incident.priority_score
