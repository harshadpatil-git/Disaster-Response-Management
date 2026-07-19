import math
from .models import NearbyFeature

def _haversine(lat1, lon1, lat2, lon2):
    """
    Calculate distance in km.
    """
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2.0)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2.0)**2
    return R * 2.0 * math.asin(math.sqrt(a))

def _find_nearby_features(lat, lon, radius_km=15, feature_type=None):
    """
    Find nearby features within radius.
    """
    features = NearbyFeature.objects.all()
    if feature_type:
        features = features.filter(feature_type=feature_type)
        
    results = []
    for f in features:
        dist = _haversine(lat, lon, f.latitude, f.longitude)
        if dist <= radius_km:
            results.append({
                'feature': f,
                'distance_km': round(dist, 1)
            })
            
    results.sort(key=lambda x: x['distance_km'])
    return results

def generate_plan(incident):
    """
    Core plan generator. Generates rule-based markdown plans.
    """
    category = incident.category
    lat = incident.latitude
    lng = incident.longitude
    people = incident.people_affected
    
    # Query nearby features
    shelters = _find_nearby_features(lat, lng, 15, 'shelter')
    hospitals = _find_nearby_features(lat, lng, 15, 'hospital')
    fire_stations = _find_nearby_features(lat, lng, 15, 'fire_station')
    high_grounds = _find_nearby_features(lat, lng, 15, 'high_ground')
    open_grounds = _find_nearby_features(lat, lng, 15, 'open_ground')
    
    input_summary = (
        f"Category: {incident.get_category_display()}, "
        f"Location: ({lat:.4f}, {lng:.4f}), "
        f"Affected Count: {people}"
    )
    
    plan_lines = []
    plan_lines.append(f"### 🚨 Personalized Rescue Plan for Incident #{incident.pk}")
    plan_lines.append(f"**Disaster Type:** {incident.get_category_display()} | **Zone:** ({lat:.4f}, {lng:.4f})")
    plan_lines.append("---")
    plan_lines.append("#### 📋 Immediate Self-Preservation Instructions")
    
    # Rule templates based on category
    if category == 'flood':
        plan_lines.append("1. **Seek Elevation:** Move immediately to the upper levels of concrete structures.")
        plan_lines.append("2. **Avoid Moving Water:** Never attempt to walk, swim, or drive through flooded roads.")
        plan_lines.append("3. **Power Down:** Shut off electricity at main switches if safety permits.")
        
        if high_grounds:
            closest = high_grounds[0]
            plan_lines.append(f"📍 **Elevated Shelter Zone:** Go to high ground at **{closest['feature'].name}** (approx {closest['distance_km']} km away).")
            if closest['feature'].description:
                plan_lines.append(f"   *Note: {closest['feature'].description}*")
                
        if shelters:
            plan_lines.append("\n**Available Rescue Shelters nearby:**")
            for i, item in enumerate(shelters[:3], 1):
                cap_txt = f" (Capacity: {item['feature'].capacity})" if item['feature'].capacity else ""
                plan_lines.append(f"{i}. **{item['feature'].name}** - {item['distance_km']} km away{cap_txt}")
                if item['feature'].contact_info:
                    plan_lines.append(f"   *Contact: {item['feature'].contact_info}*")
                    
    elif category == 'fire':
        plan_lines.append("1. **Stay Low:** Crawl below smoke concentrations to minimize inhalation.")
        plan_lines.append("2. **Evacuate:** Exit immediately. Do not collect personal belongings.")
        plan_lines.append("3. **Touch Doors:** Test door temperatures before opening. Use alternative exits if hot.")
        
        if fire_stations:
            closest = fire_stations[0]
            plan_lines.append(f"🚒 **Nearest Fire Station:** **{closest['feature'].name}** is {closest['distance_km']} km away. Rescue has been alerted.")
            
        if open_grounds:
            plan_lines.append("\n**Safe Assembly Zones:**")
            for i, item in enumerate(open_grounds[:2], 1):
                plan_lines.append(f"{i}. **{item['feature'].name}** - {item['distance_km']} km away (Clear open ground space)")

    elif category == 'earthquake':
        plan_lines.append("1. **Drop, Cover, Hold:** Hide beneath structural tables. Protect your head.")
        plan_lines.append("2. **Stay Indoors:** Avoid rushing outside during active shaking due to falling debris risk.")
        plan_lines.append("3. **Clear Hazards:** Stay away from window glasses, outer structural walls, and hanging light fixtures.")
        
        if open_grounds:
            plan_lines.append("\n**Nearest Safe Assembly points (Clear of high buildings):**")
            for i, item in enumerate(open_grounds[:3], 1):
                plan_lines.append(f"{i}. **{item['feature'].name}** - {item['distance_km']} km away")

    elif category == 'medical':
        plan_lines.append("1. **Apply Triage:** Administer basic first-aid pressure to stop bleedings.")
        plan_lines.append("2. **Positioning:** Lay unconscious patients on their side in a recovery position.")
        plan_lines.append("3. **Do Not Move:** Keep individuals with head, neck, or spine injuries stationary.")
        
        if hospitals:
            plan_lines.append("\n**Nearest Emergency Hospitals:**")
            for i, item in enumerate(hospitals[:3], 1):
                plan_lines.append(f"{i}. **{item['feature'].name}** - {item['distance_km']} km away")
                if item['feature'].contact_info:
                    plan_lines.append(f"   *Phone: {item['feature'].contact_info}*")

    elif category == 'building_collapse':
        plan_lines.append("1. **Cover Airways:** Protect your mouth and nose from inhaling structural dust.")
        plan_lines.append("2. **Signal Rescuers:** Make repetitive tapping noises on metallic pipes or structural beams. Conserve vocal energy.")
        plan_lines.append("3. **Avoid Debris:** Do not attempt to force move structural elements that could trigger further collapses.")
        
        if hospitals:
            closest_h = hospitals[0]
            plan_lines.append(f"🏥 **Triage Medical Support:** **{closest_h['feature'].name}** is situated {closest_h['distance_km']} km away.")

    else:
        plan_lines.append("1. **Establish Communication:** Alert emergency lines. Wait for rescue crews.")
        plan_lines.append("2. **Stay Safe:** Keep indoor structures or clear safe spaces depending on instructions.")
        
    # Weather context integration placeholder or static tip
    plan_lines.append("\n**Severe Weather Safety note:** Keep mobile devices charged. Secure backup power banks. Evacuate low-lying areas if forecast wind speeds exceed 25 km/h.")
    
    # Calculate items dispatch quantities recommendations
    plan_lines.append("\n#### 📦 Recommended Supply Dispatch Checklist")
    plan_lines.append(f"- **Water Bottles:** {people * 2} units (Based on 2 liters/day per individual)")
    plan_lines.append(f"- **Food Packets:** {people} packs (Dry rations/MREs)")
    plan_lines.append(f"- **First-Aid Kits:** {max(1, people // 10)} kits")
    
    plan_lines.append("\n---")
    plan_lines.append("📞 **Emergency Control Hotline:** 1078 | **National Relief Support:** 100/101")
    
    return {
        'plan_text': "\n".join(plan_lines),
        'input_summary': input_summary
    }
