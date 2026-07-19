import json
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import Profile
from incidents.models import Incident, IncidentTimeline
from volunteers.models import VolunteerProfile
from resources.models import ResourceInventory
from rescue_ai.models import NearbyFeature
from safety_guide.models import SafetyCategory, SafetyTip
from weather.models import WeatherAlertThreshold
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = "Seeds database with realistic dummy records for roles testing and live coordination demo."

    def handle(self, *args, **options):
        self.stdout.write("Seeding database records...")
        
        # 1. Create Core Users
        def get_or_create_user(username, password, first, last, role, phone, is_verified=True):
            user, created = User.objects.get_or_create(username=username, defaults={
                'first_name': first,
                'last_name': last,
                'email': f"{username}@relief-care.org"
            })
            if created or password:
                user.set_password(password)
                user.save()
            
            profile = user.profile
            profile.role = role
            profile.phone = phone
            profile.is_verified = is_verified
            # Seed default locations near Mumbai
            profile.home_latitude = 19.0760
            profile.home_longitude = 72.8777
            profile.sms_opt_in = True
            profile.save()
            return user

        admin = get_or_create_user('admin1', 'admin123', 'ControlRoom', 'Admin', 'control_room_admin', '9999999999')
        citizen = get_or_create_user('citizen1', 'citizen123', 'Raj', 'Sharma', 'citizen', '8888888888')
        volunteer = get_or_create_user('volunteer1', 'volunteer123', 'Amit', 'Patel', 'volunteer', '7777777777', is_verified=True)
        ngo = get_or_create_user('ngo_admin1', 'ngo123', 'RedCross', 'NGO', 'ngo_admin', '6666666666', is_verified=True)

        # Setup Volunteer profile details
        vol_prof, _ = VolunteerProfile.objects.get_or_create(user=volunteer)
        vol_prof.skills = ['rescue', 'medical', 'transport']
        vol_prof.organization = 'NDRF Rescue Unit'
        vol_prof.current_latitude = 19.0850
        vol_prof.current_longitude = 72.8900
        vol_prof.is_available = True
        vol_prof.save()

        # Add more volunteer profiles for distance matching testing
        v2 = get_or_create_user('volunteer2', 'volunteer123', 'Suresh', 'Raina', 'volunteer', '7777777772')
        vp2, _ = VolunteerProfile.objects.get_or_create(user=v2)
        vp2.skills = ['logistics', 'transport']
        vp2.organization = 'Robin Hood Army'
        vp2.current_latitude = 19.1300
        vp2.current_longitude = 72.8420
        vp2.is_available = True
        vp2.save()

        v3 = get_or_create_user('volunteer3', 'volunteer123', 'Priya', 'Sen', 'volunteer', '7777777773')
        vp3, _ = VolunteerProfile.objects.get_or_create(user=v3)
        vp3.skills = ['medical', 'counseling']
        vp3.organization = 'Doctors Without Borders'
        vp3.current_latitude = 19.0200
        vp3.current_longitude = 72.8500
        vp3.is_available = True
        vp3.save()
        
        self.stdout.write("Created test users for all 4 roles.")

        # 2. Seed Weather Thresholds
        WeatherAlertThreshold.objects.get_or_create(
            parameter='wind_speed',
            defaults={
                'threshold_value': 20.0,
                'comparison': 'gt',
                'alert_message_template': "Severe storm warning! High wind speed of {value} km/h detected in your sector",
                'is_active': True
            }
        )
        WeatherAlertThreshold.objects.get_or_create(
            parameter='rain_probability',
            defaults={
                'threshold_value': 70.0,
                'comparison': 'gte',
                'alert_message_template': "Heavy flooding warning forecast. Rain probability is {value}% in your area",
                'is_active': True
            }
        )

        # 3. Seed Nearby features (Shelters, hospitals, high ground landmarks)
        NearbyFeature.objects.get_or_create(name="St. George Hospital", defaults={
            'feature_type': 'hospital',
            'latitude': 19.0180,
            'longitude': 72.8450,
            'description': "Level 1 Trauma Triage medical facility",
            'contact_info': "022-22620242"
        })
        NearbyFeature.objects.get_or_create(name="BKC Exhibition Ground Shelter", defaults={
            'feature_type': 'shelter',
            'latitude': 19.0600,
            'longitude': 72.8600,
            'capacity': 1000,
            'description': "Emergency relief dome with supply kits",
            'contact_info': "022-26540000"
        })
        NearbyFeature.objects.get_or_create(name="Lonavala High Hill Ridge", defaults={
            'feature_type': 'high_ground',
            'latitude': 18.7500,
            'longitude': 73.4000,
            'description': "Elevated plateau space safe from flooding levels"
        })
        NearbyFeature.objects.get_or_create(name="Dharavi Open Ground Assembly", defaults={
            'feature_type': 'open_ground',
            'latitude': 19.0380,
            'longitude': 72.8538,
            'capacity': 5000,
            'description': "Safe clear space away from structural collapsing hazards"
        })
        
        self.stdout.write("Seeded OWM weather thresholds and Landmark features.")

        # 4. Seed NGO inventory stock
        ResourceInventory.objects.get_or_create(ngo=ngo, resource_type='food_packets', defaults={'quantity': 150, 'low_stock_threshold': 20})
        ResourceInventory.objects.get_or_create(ngo=ngo, resource_type='medical_kits', defaults={'quantity': 5, 'low_stock_threshold': 10}) # Triggers low stock flag
        ResourceInventory.objects.get_or_create(ngo=ngo, resource_type='water_bottles', defaults={'quantity': 300, 'low_stock_threshold': 50})
        ResourceInventory.objects.get_or_create(ngo=ngo, resource_type='blankets', defaults={'quantity': 100, 'low_stock_threshold': 15})

        self.stdout.write("NGO Resource inventories seeded.")

        # 5. Seed Safety Guide CMS
        def add_guide(name, slug, icon, desc, dos, donts):
            cat, _ = SafetyCategory.objects.get_or_create(name=name, defaults={'slug': slug, 'icon': icon, 'description': desc})
            cat.tips.all().delete()
            for idx, text in enumerate(dos):
                SafetyTip.objects.create(category=cat, is_do=True, text=text, order=idx)
            for idx, text in enumerate(donts):
                SafetyTip.objects.create(category=cat, is_do=False, text=text, order=idx)

        add_guide(
            "Earthquakes", "earthquakes", "bi-globe2", "Guidelines for ground shaking emergencies.",
            ["DROP to the ground, COVER your head under a table, and HOLD ON.", "Stay indoors until the shaking completely stops.", "Move to open spaces if you are already outdoors."],
            ["Do NOT use elevators under any circumstances.", "Do NOT stand near glass windows, heavy shelves, or building facades.", "Do NOT use matches or lighters due to potential gas line leaks."]
        )
        
        add_guide(
            "Floods", "floods", "bi-tsunami", "Guidelines for heavy rain, rising waters, and storms.",
            ["Move immediately to higher ground levels.", "Disconnect electrical appliances if dry.", "Keep emergency water and dry food rations ready."],
            ["Do NOT walk or drive through moving water.", "Do NOT consume food that has come into contact with floodwater.", "Do NOT touch wet electrical switches."]
        )

        add_guide(
            "Fires", "fires", "bi-fire", "Guidelines for domestic, structural, or forest fire emergencies.",
            ["Stay low underneath smoke clouds.", "Evacuate using stairs. Close doors behind you to delay fire spread.", "Stop, Drop, and Roll if your clothes catch fire."],
            ["Do NOT gather belongings before escaping.", "Do NOT open doors that feel hot to the touch.", "Do NOT use water on electrical or oil fires."]
        )

        self.stdout.write("Safety guides loaded.")

        # 6. Seed sample incidents
        inc1 = Incident.objects.create(
            reported_by=citizen,
            category='flood',
            description="Water level is rising rapidly. 15 houses are fully submerged. Evacuation boats needed.",
            people_affected=45,
            latitude=19.0710,
            longitude=72.8720,
            address="Kurla East, near Railway Station",
            status='pending',
            priority_score=82.0
        )
        IncidentTimeline.objects.create(incident=inc1, actor=citizen, action='Incident Reported', details='Citizen submitted the emergency report.')

        inc2 = Incident.objects.create(
            reported_by=citizen,
            category='medical',
            description="Elderly citizen experiencing severe cardiac arrest. Requires immediate medical attention.",
            people_affected=1,
            latitude=19.0430,
            longitude=72.8840,
            address="Chembur, Union Park Sector 3",
            status='assigned',
            priority_score=68.5
        )
        inc2.assigned_volunteers.add(volunteer)
        inc2.save()
        IncidentTimeline.objects.create(incident=inc2, actor=citizen, action='Incident Reported', details='Incident logged on database.')
        IncidentTimeline.objects.create(incident=inc2, actor=admin, action='Rescuer Dispatched', details='Admin dispatched volunteer1 to the location.')

        self.stdout.write("Successfully seeded Mumbai sample disaster incidents.")
        self.stdout.write(self.style.SUCCESS("Demo database seeding complete!"))
