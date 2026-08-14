"""
Test suite for Mergington High School Activities API
Uses AAA (Arrange-Act-Assert) pattern for test structure
"""

import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_test_data():
    """Setup clean test data before each test"""
    activities.clear()
    activities.update({
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 2,
            "participants": ["existing1@mergington.edu", "existing2@mergington.edu"]
        },
        "Programming Class": {
            "description": "Learn programming fundamentals",
            "schedule": "Tuesdays and Thursdays, 3:30 PM - 4:30 PM",
            "max_participants": 3,
            "participants": ["student1@mergington.edu"]
        },
        "Small Activity": {
            "description": "Test activity with capacity of 1",
            "schedule": "Monday, 2:00 PM - 3:00 PM",
            "max_participants": 1,
            "participants": ["full@mergington.edu"]
        }
    })
    yield
    activities.clear()


# ============================================================================
# GET /activities TESTS
# ============================================================================

class TestGetActivitiesEndpoint:
    """Tests for GET /activities endpoint"""
    
    def test_get_all_activities_returns_success(self):
        """ARRANGE-ACT-ASSERT: Verify GET activities returns 200"""
        # Arrange: Test data is set up in fixture
        
        # Act: Make GET request
        response = client.get("/activities")
        data = response.json()
        
        # Assert: Verify response
        assert response.status_code == 200
        assert len(data) == 3
        assert "Chess Club" in data
    
    def test_get_activities_returns_correct_structure(self):
        """ARRANGE-ACT-ASSERT: Verify activities have all required fields"""
        # Arrange: Expected fields in each activity
        expected_fields = {"description", "schedule", "max_participants", "participants"}
        
        # Act: Get activities from API
        response = client.get("/activities")
        data = response.json()
        
        # Assert: Each activity has required fields
        for activity_name, activity_data in data.items():
            assert set(activity_data.keys()) == expected_fields
    
    def test_get_activities_shows_participants(self):
        """ARRANGE-ACT-ASSERT: Verify participants are included"""
        # Arrange: Known participants
        
        # Act: Get activities
        response = client.get("/activities")
        data = response.json()
        
        # Assert: Verify participants are returned
        assert data["Chess Club"]["participants"] == ["existing1@mergington.edu", "existing2@mergington.edu"]


# ============================================================================
# POST /activities/{activity}/signup TESTS
# ============================================================================

class TestSignupEndpoint:
    """Tests for POST /activities/{activity}/signup endpoint"""
    
    def test_valid_signup_succeeds(self):
        """ARRANGE-ACT-ASSERT: Valid signup returns 200"""
        # Arrange: Prepare valid signup data
        activity = "Programming Class"
        email = "newstudent@mergington.edu"
        
        # Act: Submit signup request
        response = client.post(f"/activities/{activity}/signup?email={email}")
        data = response.json()
        
        # Assert: Verify success
        assert response.status_code == 200
        assert "Successfully signed up" in data["message"]
    
    def test_duplicate_signup_rejected(self):
        """ARRANGE-ACT-ASSERT: Duplicate signup returns 409 Conflict"""
        # Arrange: Email already signed up
        activity = "Chess Club"
        email = "existing1@mergington.edu"
        
        # Act: Try to signup again
        response = client.post(f"/activities/{activity}/signup?email={email}")
        data = response.json()
        
        # Assert: Verify conflict error
        assert response.status_code == 409
        assert "already signed up" in data["detail"]
    
    def test_invalid_email_domain_rejected(self):
        """ARRANGE-ACT-ASSERT: Non-mergington email returns 400"""
        # Arrange: Invalid email
        activity = "Programming Class"
        email = "student@gmail.com"
        
        # Act: Try to signup with invalid email
        response = client.post(f"/activities/{activity}/signup?email={email}")
        data = response.json()
        
        # Assert: Verify bad request
        assert response.status_code == 400
        assert "mergington.edu" in data["detail"]
    
    def test_nonexistent_activity_returns_404(self):
        """ARRANGE-ACT-ASSERT: Non-existent activity returns 404"""
        # Arrange: Activity that doesn't exist
        activity = "Fake Club"
        email = "student@mergington.edu"
        
        # Act: Try to signup for non-existent activity
        response = client.post(f"/activities/{activity}/signup?email={email}")
        data = response.json()
        
        # Assert: Verify not found error
        assert response.status_code == 404
    
    def test_full_activity_signup_rejected(self):
        """ARRANGE-ACT-ASSERT: Signup for full activity returns 409"""
        # Arrange: Activity at max capacity
        activity = "Small Activity"
        email = "newstudent@mergington.edu"
        
        # Act: Try to signup for full activity
        response = client.post(f"/activities/{activity}/signup?email={email}")
        data = response.json()
        
        # Assert: Verify conflict error
        assert response.status_code == 409
        assert "full" in data["detail"]
    
    def test_valid_email_formats_accepted(self):
        """ARRANGE-ACT-ASSERT: Email validation accepts multiple formats"""
        # Arrange: Test email formats with different valid patterns
        # Use different activities to avoid capacity constraints from other tests
        format_tests = [
            ("format.test@mergington.edu", "Chess Club"),
            ("underscore_user@mergington.edu", "Small Activity"),  
            ("number123@mergington.edu", "Programming Class")
        ]
        
        # Act & Assert: Verify each email format is accepted (or fails for right reason)
        for email, activity in format_tests:
            # Clear the activity to ensure room
            activities[activity]["participants"].clear()
            
            response = client.post(f"/activities/{activity}/signup?email={email}")
            # Should succeed - valid email format and cleared capacity
            assert response.status_code == 200, f"Email {email} failed with: {response.json()}"
            assert email in activities[activity]["participants"]


# ============================================================================
# DELETE /activities/{activity}/unregister TESTS
# ============================================================================

class TestUnregisterEndpoint:
    """Tests for DELETE /activities/{activity}/unregister endpoint"""
    
    def test_valid_unregister_succeeds(self):
        """ARRANGE-ACT-ASSERT: Valid unregister returns 200"""
        # Arrange: Participant to unregister
        activity = "Chess Club"
        email = "existing1@mergington.edu"
        
        # Act: Submit unregister request
        response = client.delete(f"/activities/{activity}/unregister?email={email}")
        data = response.json()
        
        # Assert: Verify success
        assert response.status_code == 200
        assert "Successfully unregistered" in data["message"]
    
    def test_unregister_removes_participant(self):
        """ARRANGE-ACT-ASSERT: Unregister removes participant from list"""
        # Arrange: Known participant count
        activity = "Chess Club"
        email = "existing1@mergington.edu"
        initial_count = len(activities[activity]["participants"])
        
        # Act: Unregister participant
        response = client.delete(f"/activities/{activity}/unregister?email={email}")
        
        # Assert: Participant count decreased
        assert response.status_code == 200
        assert len(activities[activity]["participants"]) == initial_count - 1
        assert email not in activities[activity]["participants"]
    
    def test_unregister_nonexistent_participant_fails(self):
        """ARRANGE-ACT-ASSERT: Unregister non-existent participant returns 400"""
        # Arrange: Email not signed up
        activity = "Chess Club"
        email = "noone@mergington.edu"
        
        # Act: Try to unregister non-existent participant
        response = client.delete(f"/activities/{activity}/unregister?email={email}")
        data = response.json()
        
        # Assert: Verify error
        assert response.status_code == 400
        assert "not registered" in data["detail"]
    
    def test_unregister_from_nonexistent_activity_fails(self):
        """ARRANGE-ACT-ASSERT: Unregister from non-existent activity returns 404"""
        # Arrange: Non-existent activity
        activity = "Fake Club"
        email = "student@mergington.edu"
        
        # Act: Try to unregister from non-existent activity
        response = client.delete(f"/activities/{activity}/unregister?email={email}")
        data = response.json()
        
        # Assert: Verify error
        assert response.status_code == 404


# ============================================================================
# INTEGRATION TESTS (Complete Workflows)
# ============================================================================

class TestIntegrationScenarios:
    """Integration tests for complete user workflows"""
    
    def test_complete_signup_to_view_flow(self):
        """ARRANGE-ACT-ASSERT: Student signs up and is displayed"""
        # Arrange: New student
        activity = "Programming Class"
        email = "alice@mergington.edu"
        
        # Act: Sign up
        signup_response = client.post(f"/activities/{activity}/signup?email={email}")
        
        # Act: Fetch activities to verify
        get_response = client.get("/activities")
        updated_activities = get_response.json()
        
        # Assert: Signup succeeded and participant visible
        assert signup_response.status_code == 200
        assert email in updated_activities[activity]["participants"]
    
    def test_signup_then_unregister_workflow(self):
        """ARRANGE-ACT-ASSERT: Student signs up then unregisters"""
        # Arrange: Student email
        activity = "Programming Class"
        email = "bob@mergington.edu"
        
        # Act: Sign up
        signup_response = client.post(f"/activities/{activity}/signup?email={email}")
        assert signup_response.status_code == 200
        
        # Act: Unregister
        unregister_response = client.delete(f"/activities/{activity}/unregister?email={email}")
        
        # Assert: Both operations succeeded
        assert unregister_response.status_code == 200
        assert email not in activities[activity]["participants"]
    
    def test_fill_then_unregister_allows_new_signup(self):
        """ARRANGE-ACT-ASSERT: Unregister frees spot for new signup"""
        # Arrange: Full activity
        activity = "Small Activity"
        unregister_email = "full@mergington.edu"
        new_email = "newstudent@mergington.edu"
        
        # Act: Unregister current participant
        unregister_response = client.delete(f"/activities/{activity}/unregister?email={unregister_email}")
        
        # Act: Sign up new participant
        signup_response = client.post(f"/activities/{activity}/signup?email={new_email}")
        
        # Assert: Both succeed, capacity respected
        assert unregister_response.status_code == 200
        assert signup_response.status_code == 200
        assert new_email in activities[activity]["participants"]
        assert unregister_email not in activities[activity]["participants"]
