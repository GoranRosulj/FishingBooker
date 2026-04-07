# Tests for GET /crew_member_photos endpoint (not protected, requires crew_member_id query param)

import pytest
from helpers.photo_helpers import PhotoHelpers


# Ensures crew member has a photo before test
@pytest.fixture
def crew_member_with_photo_ensured(api_client, crew_member_with_photo):
    PhotoHelpers.get_or_create_photo(api_client, crew_member_with_photo)
    return crew_member_with_photo


# Ensures crew member has NO photo before test
@pytest.fixture
def crew_member_without_photo_ensured(api_client, crew_member_without_photo):
    PhotoHelpers.delete_existing_photo(api_client, crew_member_without_photo)
    return crew_member_without_photo


# Positive test cases for GET endpoint
class TestGetCrewMemberPhotosPositive:
    
    # Successfully retrieve photos for a crew member who has photos
    def test_get_photos_for_crew_member_with_photos(self, api_client, crew_member_with_photo_ensured):
        response = api_client.get_photos(crew_member_with_photo_ensured)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        
        data = response.json()["data"]
        assert data["id"] is not None
        assert data["crew_member_id"] == crew_member_with_photo_ensured
    
    # GET for crew member without photo returns 204 No Content
    def test_get_photos_returns_no_content(self, api_client, crew_member_without_photo_ensured):
        response = api_client.get_photos(crew_member_without_photo_ensured)
        
        assert response.status_code == 204, \
            f"Expected 204, got {response.status_code}: {response.text}"
    
    # GET endpoint works without Token header
    def test_get_photos_without_token_header(self, api_client, crew_member_with_photo_ensured):
        response = api_client.get_photos_without_token(crew_member_with_photo_ensured)
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
    
    # GET photo of crew member that belongs to different captain
    def test_get_photos_for_other_captains_crew_member(self, api_client, api_config):
        response = api_client.get_photos(api_config.OTHER_CAPTAIN_CREW_MEMBER)
        
        assert response.status_code == 200, \
            f"Expected 200, got {response.status_code}: {response.text}"


# Negative test cases for GET endpoint
class TestGetCrewMemberPhotosNegative:
    
    # Request without required crew_member_id parameter, expects 422
    def test_get_photos_without_crew_member_id(self, api_client):
        response = api_client.get("/crew_member_photos")
        
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        
        body = response.json()
        assert body["error"] == "This value should not be null."
        assert body["id"] == "is-null-error"
    
    # Request with non-numeric crew_member_id, expects 422
    def test_get_photos_with_invalid_crew_member_id(self, api_client):
        response = api_client.get_photos("invalid_string")
        
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        
        body = response.json()
        assert body["error"] == "Please enter an integer."
        assert body["id"] == "not-synchronized-error"
    
    # Request with special characters in crew_member_id, expects 422
    def test_get_photos_with_special_characters(self, api_client):
        response = api_client.get_photos("!@#$%^&*()")
        
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        
        body = response.json()
        assert body["error"] == "Please enter an integer."
        assert body["id"] == "not-synchronized-error"
    
    # Request with nonexistent crew_member_id, expects 404
    def test_get_photos_with_nonexistent_crew_member_id(self, api_client):
        response = api_client.get_photos(999999999)
        
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
        
        body = response.json()
        assert body["error"] == "Crew member not found."
        assert body["id"] == "crew-member-not-found"
    
    # Request with negative crew_member_id, expects 422
    def test_get_photos_with_negative_crew_member_id(self, api_client):
        response = api_client.get_photos(-1)
        
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        
        body = response.json()
        assert body["error"] == "This value should be positive."
        assert body["id"] == "too-low-error"
    
    # SQL injection in crew_member_id, expects 422
    def test_get_photos_with_sql_injection(self, api_client):
        response = api_client.get_photos("1; DROP TABLE crew_members;--")
        
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        
        body = response.json()
        assert body["error"] == "Please enter an integer."
        assert body["id"] == "not-synchronized-error"
    
    # Request with crew_member_id exceeding max int64, expects 422
    def test_get_photos_with_id_exceeding_max_int(self, api_client):
        response = api_client.get_photos("9999999999999999999")
        
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        
        body = response.json()
        assert body["error"] == "Please enter an integer."
        assert body["id"] == "not-synchronized-error"
