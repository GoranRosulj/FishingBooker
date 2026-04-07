# Tests for DELETE /crew_member_photos/:crew_member_photo_id endpoint (protected, authorized, captains only)

import pytest
from helpers.photo_helpers import PhotoHelpers


# Ensures a photo exists and returns its ID (for tests that need existing photo but won't delete it)
@pytest.fixture
def existing_photo_id(api_client, api_config):
    return PhotoHelpers.get_or_create_photo(
        api_client, api_config.CREW_MEMBER_WITH_PHOTO_1
    )


# Creates a photo for deletion testing (uses different crew member to avoid conflicts)
@pytest.fixture
def photo_id_for_deletion(api_client, api_config):
    return PhotoHelpers.get_or_create_photo(
        api_client, api_config.CREW_MEMBER_WITHOUT_PHOTO_1
    )


# Positive test cases for DELETE endpoint
class TestDeleteCrewMemberPhotosPositive:
    
    # Successfully delete an existing photo, expects 204 No Content
    def test_delete_photo_successfully(self, api_client, photo_id_for_deletion):
        response = api_client.delete(photo_id_for_deletion)
        
        assert response.status_code == 204, \
            f"Expected 204, got {response.status_code}: {response.text}"


# Negative test cases for DELETE endpoint
class TestDeleteCrewMemberPhotosNegative:
    
    # Delete photo without Token header, expects 401 Unauthorized
    def test_delete_photo_without_authentication(self, api_client, existing_photo_id):
        response = api_client.delete_without_token(existing_photo_id)
        
        assert response.status_code == 401, \
            f"Expected 401, got {response.status_code}: {response.text}"
    
    # Delete photo with invalid authentication token, expects 401 Unauthorized
    def test_delete_photo_with_invalid_token(self, api_client, existing_photo_id):
        response = api_client.delete_with_invalid_token(existing_photo_id)
        
        assert response.status_code == 401, \
            f"Expected 401, got {response.status_code}: {response.text}"
    
    # Delete a photo that doesn't exist, expects 404
    def test_delete_nonexistent_photo(self, api_client):
        response = api_client.delete(999999999)
        
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
    
    # Delete with non-numeric photo ID, expects 500
    def test_delete_photo_with_invalid_id_format(self, api_client):
        response = api_client.delete("invalid_id")
        
        assert response.status_code == 500, \
            f"Expected 500, got {response.status_code}: {response.text}"
    
    # Delete a photo belonging to different captain, expects 403
    def test_delete_photo_not_owned_by_captain(self, api_client, api_config):
        photo_id = PhotoHelpers.get_existing_photo_id(
            api_client, api_config.OTHER_CAPTAIN_CREW_MEMBER
        )
        
        response = api_client.delete(photo_id)
        
        assert response.status_code == 403, \
            f"Expected 403, got {response.status_code}: {response.text}"
    
    # Try to delete the same photo twice, second should return 404
    def test_delete_photo_twice(self, api_client, photo_id_for_deletion):
        first_response = api_client.delete(photo_id_for_deletion)
        assert first_response.status_code == 204, \
            f"First delete failed: {first_response.status_code}: {first_response.text}"
        
        second_response = api_client.delete(photo_id_for_deletion)
        assert second_response.status_code == 404, \
            f"Expected 404 for second delete, got {second_response.status_code}: {second_response.text}"
    
    # Delete photo with negative ID, expects 404
    def test_delete_photo_with_negative_id(self, api_client):
        response = api_client.delete(-1)
        
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
    
    # SQL injection in photo ID, expects 400
    def test_delete_photo_sql_injection_in_id(self, api_client):
        response = api_client.delete("1; DROP TABLE photos;--")
        
        assert response.status_code == 400, \
            f"Expected 400, got {response.status_code}: {response.text}"
    
    # Delete with special characters in photo ID, expects 400
    def test_delete_photo_with_special_characters(self, api_client):
        response = api_client.delete("!@#$%^")
        
        assert response.status_code == 400, \
            f"Expected 400, got {response.status_code}: {response.text}"
    
    # Delete with photo ID exceeding max int64, expects 500
    def test_delete_photo_with_id_exceeding_max_int(self, api_client):
        response = api_client.delete("9999999999999999999")
        
        assert response.status_code == 500, \
            f"Expected 500, got {response.status_code}: {response.text}"
