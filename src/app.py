"""
High School Management System API

A super simple FastAPI application that allows students to view and sign up
for extracurricular activities at Mergington High School.
"""

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
import os
import json
import re
from pathlib import Path

app = FastAPI(title="Mergington High School API",
              description="API for viewing and signing up for extracurricular activities")

# Mount the static files directory
current_dir = Path(__file__).parent
app.mount("/static", StaticFiles(directory=os.path.join(Path(__file__).parent,
          "static")), name="static")

# Path to activities data file
ACTIVITIES_FILE = Path(__file__).parent / "activities.json"

# In-memory activity database
activities = {}


def load_activities():
    """Load activities from JSON file"""
    global activities
    if ACTIVITIES_FILE.exists():
        with open(ACTIVITIES_FILE, 'r') as f:
            activities = json.load(f)
    else:
        # Initialize with default activities if file doesn't exist
        activities = {
            "Chess Club": {
                "description": "Learn strategies and compete in chess tournaments",
                "schedule": "Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 12,
                "participants": ["michael@mergington.edu", "daniel@mergington.edu"]
            },
            "Programming Class": {
                "description": "Learn programming fundamentals and build software projects",
                "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
                "max_participants": 20,
                "participants": ["emma@mergington.edu", "sophia@mergington.edu"]
            },
            "Gym Class": {
                "description": "Physical education and sports activities",
                "schedule": "Mondays, Wednesdays, Fridays, 2:00 PM - 3:00 PM",
                "max_participants": 30,
                "participants": ["john@mergington.edu", "olivia@mergington.edu"]
            },
            "Basketball Team": {
                "description": "Competitive basketball training and games",
                "schedule": "Tuesdays and Thursdays, 4:00 PM - 6:00 PM",
                "max_participants": 15,
                "participants": []
            },
            "Swimming Club": {
                "description": "Swimming training and water sports",
                "schedule": "Mondays and Wednesdays, 3:30 PM - 5:00 PM",
                "max_participants": 20,
                "participants": []
            },
            "Art Studio": {
                "description": "Express creativity through painting and drawing",
                "schedule": "Wednesdays, 3:30 PM - 5:00 PM",
                "max_participants": 15,
                "participants": []
            },
            "Drama Club": {
                "description": "Theater arts and performance training",
                "schedule": "Tuesdays, 4:00 PM - 6:00 PM",
                "max_participants": 25,
                "participants": []
            },
            "Debate Team": {
                "description": "Learn public speaking and argumentation skills",
                "schedule": "Thursdays, 3:30 PM - 5:00 PM",
                "max_participants": 16,
                "participants": []
            },
            "Science Club": {
                "description": "Hands-on experiments and scientific exploration",
                "schedule": "Fridays, 3:30 PM - 5:00 PM",
                "max_participants": 20,
                "participants": []
            }
        }
        save_activities()


def save_activities():
    """Save activities to JSON file"""
    with open(ACTIVITIES_FILE, 'w') as f:
        json.dump(activities, f, indent=2)


def validate_email(email: str) -> bool:
    """Validate email format and domain"""
    pattern = r'^[a-zA-Z0-9._%+-]+@mergington\.edu$'
    return re.match(pattern, email) is not None


def is_student_already_signed_up(activity_name: str, email: str) -> bool:
    """Check if student is already signed up for this activity"""
    if activity_name not in activities:
        return False
    return email in activities[activity_name]["participants"]


def is_activity_full(activity_name: str) -> bool:
    """Check if activity has reached max participants"""
    if activity_name not in activities:
        return False
    activity = activities[activity_name]
    return len(activity["participants"]) >= activity["max_participants"]


# Load activities on startup
load_activities()


@app.get("/")
def root():
    return RedirectResponse(url="/static/index.html")


@app.get("/activities")
def get_activities():
    return activities


@app.post("/activities/{activity_name}/signup")
def signup_for_activity(activity_name: str, email: str):
    """Sign up a student for an activity"""
    
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    # Validate email format and domain
    if not validate_email(email):
        raise HTTPException(status_code=400, detail="Invalid email. Please use a valid @mergington.edu email address")
    
    # Check if student is already signed up
    if is_student_already_signed_up(activity_name, email):
        raise HTTPException(status_code=409, detail=f"You are already signed up for {activity_name}")
    
    # Check if activity is full
    if is_activity_full(activity_name):
        raise HTTPException(status_code=409, detail=f"{activity_name} is full. No spots available")
    
    # Add student to activity
    activities[activity_name]["participants"].append(email)
    
    # Save to file
    save_activities()
    
    return {"message": f"Successfully signed up {email} for {activity_name}"}


@app.delete("/activities/{activity_name}/unregister")
def unregister_from_activity(activity_name: str, email: str):
    """Unregister a student from an activity"""
    
    # Validate activity exists
    if activity_name not in activities:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    # Check if student is signed up
    if email not in activities[activity_name]["participants"]:
        raise HTTPException(status_code=400, detail=f"Student is not registered for {activity_name}")
    
    # Remove student from activity
    activities[activity_name]["participants"].remove(email)
    
    # Save to file
    save_activities()
    
    return {"message": f"Successfully unregistered {email} from {activity_name}"}
