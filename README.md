# Relief-Care — Real-Time Disaster Response & Coordination Platform

Relief-Care is a full-stack Django 5.x real-time disaster management and coordination platform. It coordinates rescue efforts by bridging citizens in distress, active volunteers, NGOs, and control rooms.

---

## Technical Stack
- **Backend:** Django 5.x / Python 3.11+
- **Database:** MySQL (primary) with automatic fallback to SQLite for local development (toggled via `.env`).
- **Frontend:** HTML5 + Vanilla JS + CSS3 + Bootstrap 5 (CDN)
- **Maps:** Leaflet.js with free OpenStreetMap tiles (no API keys required).
- **Weather Data:** OpenWeatherMap free-tier API integrations.
- **AI Chatbot:** Local rule-based checklist engine mapping landmarks and coordinates.
- **SMS System:** Abstracted `NotificationService` simulating console SMS dispatches (stubs included for Twilio / Fast2SMS).

---

## Setup & Local Installation

### 1. Clone or Move to Project Directory
Ensure your files are placed in:
`D:\Study\Pre Placement Training\Django_Project\RescueNet`

### 2. Configure Environment Variables
Copy `.env.example` to `.env` or write a new `.env` file at the project root:
```ini
# Django settings
SECRET_KEY=django-insecure-relief-care-dev-key-change-in-production-2024
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration (MySQL is primary, SQLite fallback if False)
USE_MYSQL=False
DB_NAME=relief_care
DB_USER=root
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=3306

# OpenWeatherMap API (optional, leave blank for local mock fallback forecasts)
OPENWEATHERMAP_API_KEY=
```

### 3. Initialize Virtual Environment & Install Dependencies
Run the following commands in your terminal:
```bash
# Create venv
python -m venv venv

# Activate venv
# On Windows:
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 4. Apply Database Migrations
Create and execute migrations schemas:
```bash
python manage.py makemigrations accounts core incidents volunteers resources notifications weather rescue_ai safety_guide dashboard
python manage.py migrate
```

### 5. Seed Demonstration Database
Populate the database with realistic Mumbai coordinates data, test citizens, volunteers, safety guides, and stock items:
```bash
python manage.py seed_demo_data
```

### 6. Start Development Server
Run the local dev server:
```bash
python manage.py runserver
```
Open your browser and navigate to: `http://127.0.0.1:8000/`

---

## Demonstration Credentials

You can test roles workflows using the following seeded credentials:

| Username | Password | Role | Features |
|---|---|---|---|
| `admin1` | `admin123` | Control Room Admin | Live stats cards, Map coordinates, CSV exports, user verification. |
| `citizen1` | `citizen123` | Citizen (Public User) | Report incidents, AJAX status tracking, AI chatbot guidelines, weather radius. |
| `volunteer1` | `volunteer123` | Volunteer Rescuer | Open queue tables, sync GPS track coords, accept assignments, update statuses. |
| `ngo_admin1` | `ngo123` | NGO Admin | Stock inventories management, resource dispatches, low stock alert flags. |

---

## Scheduled Weather Alert Scan

To test the automated weather forecast warning script (simulated cron scan), run:
```bash
python manage.py check_weather_alerts
```
This script scans citizens opted in to SMS, checks local coordinates against storm/rain thresholds, and dispatches warnings.
