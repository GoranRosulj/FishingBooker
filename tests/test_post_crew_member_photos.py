# Tests for POST /crew_member_photos endpoint (protected, authorized, captains only)

import pytest
from helpers.photo_helpers import PhotoHelpers


# Ensures crew member without photo (3335) has no photo before test
@pytest.fixture
def crew_member_without_photo_ensured(api_client, crew_member_without_photo):
    PhotoHelpers.delete_existing_photo(api_client, crew_member_without_photo)
    return crew_member_without_photo


# Ensures crew member with photo (3333) has a photo before test
@pytest.fixture
def crew_member_with_photo_ensured(api_client, crew_member_with_photo):
    PhotoHelpers.get_or_create_photo(api_client, crew_member_with_photo)
    return crew_member_with_photo


# Positive test cases for POST endpoint
class TestPostCrewMemberPhotosPositive:
    
    # Successfully upload JPEG for crew member with no photo yet, expects 200 OK
    def test_upload_photo_for_crew_member_successfully(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post_crew_member_photo(
            crew_member_without_photo_ensured,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 200, \
            f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()["data"]
        assert "id" in data
        assert data["crew_member_id"] == crew_member_without_photo_ensured
    
    # Upload valid PNG image, expects 200 OK
    def test_upload_photo_with_valid_png_format(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post_crew_member_photo(
            crew_member_without_photo_ensured,
            PhotoHelpers.PHOTO_SMALL_PNG
        )
        assert response.status_code == 200, \
            f"Expected 200, got {response.status_code}: {response.text}"
    
    # Upload large file still under API max size, expects 200 OK
    def test_upload_photo_under_size_limit(self, api_client, crew_member_without_photo_ensured, api_config):
        file_size = len(PhotoHelpers.load_photo(PhotoHelpers.PHOTO_LARGE_JPG))
        assert file_size < api_config.MAX_PHOTO_SIZE_BYTES, \
            f"Test image is {file_size} bytes, should be less than {api_config.MAX_PHOTO_SIZE_BYTES}"
        
        response = api_client.post_crew_member_photo(
            crew_member_without_photo_ensured,
            PhotoHelpers.PHOTO_LARGE_JPG
        )
        assert response.status_code == 200, \
            f"Expected 200, got {response.status_code}: {response.text}"


# Negative test cases for POST endpoint
class TestPostCrewMemberPhotosNegative:
    
    # Second upload when crew member already has a photo, expects 422 Unprocessable Entity
    def test_upload_photo_when_photo_already_exists(self, api_client, crew_member_with_photo_ensured):
        response = api_client.post_crew_member_photo(
            crew_member_with_photo_ensured,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "crew-member-photo-already-exists"
        assert body.get("error") == "Crew member has a photo already."
    
    # POST without required app headers, expects 403 Forbidden
    def test_upload_photo_without_headers(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post(
            PhotoHelpers.ENDPOINT,
            data={"crew_member_id": str(crew_member_without_photo_ensured)},
            files=PhotoHelpers.build_photo_files(PhotoHelpers.PHOTO_SMALL_JPG),
            use_auth_headers=False,
        )
        assert response.status_code == 403, \
            f"Expected 403, got {response.status_code}: {response.text[:500]}"
    
    # POST without Token header (other headers present), expects 401 Unauthorized
    def test_upload_photo_without_token(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post_crew_member_photo_without_token(
            crew_member_without_photo_ensured,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 401, \
            f"Expected 401, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "unauthorized"
        assert body.get("error") == (
            "Missing or invalid authentication. Please authenticate to access this resource."
        )
    
    # POST with invalid Token header, expects 401 Unauthorized
    def test_upload_photo_with_invalid_token(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post_crew_member_photo_with_invalid_token(
            crew_member_without_photo_ensured,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 401, \
            f"Expected 401, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "api_token_invalid"
        assert body.get("error") == (
            "Missing or invalid authentication. Please authenticate to access this resource."
        )
    
    # Multipart upload without crew_member_id, expects 422 Unprocessable Entity
    def test_upload_photo_without_crew_member_id(self, api_client):
        response = api_client.post(
            PhotoHelpers.ENDPOINT,
            files=PhotoHelpers.build_photo_files(PhotoHelpers.PHOTO_SMALL_JPG)
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "is-null-error"
        assert body.get("error") == "This value should not be null."
    
    # Multipart upload without photo file, expects 422 Unprocessable Entity
    def test_upload_photo_without_photo_file(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post(
            PhotoHelpers.ENDPOINT,
            data={"crew_member_id": str(crew_member_without_photo_ensured)}
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "is-null-error"
        assert body.get("error") == "This value should not be null."
    
    # Empty POST body, expects 422 Unprocessable Entity
    def test_upload_photo_with_empty_request_body(self, api_client):
        response = api_client.post(PhotoHelpers.ENDPOINT)
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "is-null-error"
        assert body.get("error") == "Unprocessable data"
    
    # File larger than allowed maximum, expects 422 Unprocessable Entity
    def test_upload_photo_exceeding_size_limit(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post_crew_member_photo(
            crew_member_without_photo_ensured,
            PhotoHelpers.FILE_TOO_LARGE
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "too-large-error"
    
    # Non-integer crew_member_id string, expects 422 Unprocessable Entity
    def test_upload_photo_with_invalid_crew_member_id_format(self, api_client):
        response = api_client.post(
            PhotoHelpers.ENDPOINT,
            data={"crew_member_id": "invalid_string"},
            files=PhotoHelpers.build_photo_files(PhotoHelpers.PHOTO_SMALL_JPG)
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "not-synchronized-error"
        assert body.get("error") == "Please enter an integer."
    
    # crew_member_id does not exist, expects 404 Not Found
    def test_upload_photo_for_nonexistent_crew_member(self, api_client):
        response = api_client.post_crew_member_photo(999999999, PhotoHelpers.PHOTO_SMALL_JPG)
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "crew-member-not-found"
        assert body.get("error") == "Crew member not found."
    
    # Crew member belongs to another captain, expects 403 Forbidden
    def test_upload_photo_for_crew_member_not_owned_by_captain(self, api_client, api_config):
        response = api_client.post_crew_member_photo(
            api_config.OTHER_CAPTAIN_CREW_MEMBER,
            PhotoHelpers.PHOTO_SMALL_JPG,
        )
        assert response.status_code == 403, \
            f"Expected 403, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "access-denied"
        assert body.get("error") == (
            "Access denied. Please ensure you are authorized to access this resource."
        )
    
    # Non-image file as photo, expects 422 Unprocessable Entity
    def test_upload_non_image_file(self, api_client, crew_member_without_photo_ensured):
        response = api_client.post_crew_member_photo(
            crew_member_without_photo_ensured,
            PhotoHelpers.FILE_TEXT
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "invalid-mime-type-error"
        assert body.get("error") == "This file is not a valid image."
    
    # Negative crew_member_id, expects 422 Unprocessable Entity
    def test_upload_photo_with_negative_crew_member_id(self, api_client):
        response = api_client.post_crew_member_photo(-1, PhotoHelpers.PHOTO_SMALL_JPG)
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "too-low-error"
        assert body.get("error") == "This value should be positive."
    
    # Malicious string as crew_member_id rejected as non-integer, expects 422 Unprocessable Entity
    def test_upload_photo_sql_injection_in_crew_member_id(self, api_client):
        response = api_client.post(
            PhotoHelpers.ENDPOINT,
            data={"crew_member_id": "1; DROP TABLE photos;--"},
            files=PhotoHelpers.build_photo_files(PhotoHelpers.PHOTO_SMALL_JPG)
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "not-synchronized-error"
        assert body.get("error") == "Please enter an integer."
