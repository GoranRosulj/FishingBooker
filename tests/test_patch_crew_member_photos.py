# Tests for PATCH /crew_member_photos/:id endpoint (via POST with _method: patch)

import pytest
from helpers.photo_helpers import PhotoHelpers


# Ensures crew member with photo (3333) has a photo before test
@pytest.fixture
def crew_member_with_photo_ensured(api_client, crew_member_with_photo):
    PhotoHelpers.get_or_create_photo(api_client, crew_member_with_photo)
    return crew_member_with_photo


# Photo id for PATCH tests (same crew member as crew_member_with_photo_ensured)
@pytest.fixture
def existing_photo_id(api_client, crew_member_with_photo_ensured):
    return PhotoHelpers.get_existing_photo_id(
        api_client, crew_member_with_photo_ensured
    )


# Positive test cases for PATCH endpoint
class TestPatchCrewMemberPhotosPositive:
    
    # Successfully update an existing photo using POST with _method: patch, expects 200 OK
    def test_update_photo_successfully(
        self, api_client, existing_photo_id, crew_member_with_photo_ensured
    ):
        response = api_client.patch_crew_member_photo(
            existing_photo_id,
            PhotoHelpers.PHOTO_MEDIUM_JPG
        )
        assert response.status_code == 200, \
            f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()["data"]
        assert data["id"] is not None
        assert data["crew_member_id"] == crew_member_with_photo_ensured
    
    # Update with valid PNG, expects 200 OK
    def test_update_photo_with_valid_png_format(
        self, api_client, existing_photo_id, crew_member_with_photo_ensured
    ):
        response = api_client.patch_crew_member_photo(
            existing_photo_id,
            PhotoHelpers.PHOTO_SMALL_PNG
        )
        assert response.status_code == 200, \
            f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()["data"]
        assert data["id"] is not None
        assert data["crew_member_id"] == crew_member_with_photo_ensured
    
    # Large file under max size, expects 200 OK
    def test_update_photo_under_size_limit(
        self, api_client, existing_photo_id, crew_member_with_photo_ensured, api_config
    ):
        file_size = len(PhotoHelpers.load_photo(PhotoHelpers.PHOTO_LARGE_JPG))
        assert file_size < api_config.MAX_PHOTO_SIZE_BYTES, \
            f"Test image is {file_size} bytes, should be less than {api_config.MAX_PHOTO_SIZE_BYTES}"
        
        response = api_client.patch_crew_member_photo(
            existing_photo_id,
            PhotoHelpers.PHOTO_LARGE_JPG
        )
        assert response.status_code == 200, \
            f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()["data"]
        assert data["id"] is not None
        assert data["crew_member_id"] == crew_member_with_photo_ensured


# Negative test cases for PATCH endpoint
class TestPatchCrewMemberPhotosNegative:
    
    # POST to photo URL without _method, expects 404 Not Found
    def test_update_photo_without_method_field(self, api_client, existing_photo_id):
        response = api_client.post(
            f"{PhotoHelpers.ENDPOINT}/{existing_photo_id}",
            files=PhotoHelpers.build_photo_files(PhotoHelpers.PHOTO_SMALL_JPG)
        )
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
        assert response.json().get("error") == "NotFound! "
    
    # POST to photo URL with _method put, expects 404 Not Found
    def test_update_photo_with_wrong_method_value(self, api_client, existing_photo_id):
        response = api_client.post(
            f"{PhotoHelpers.ENDPOINT}/{existing_photo_id}",
            data={"_method": "put"},
            files=PhotoHelpers.build_photo_files(PhotoHelpers.PHOTO_SMALL_JPG)
        )
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
        assert response.json().get("error") == "NotFound! "
    
    # PATCH without required app headers, expects 403 Forbidden
    def test_update_photo_without_headers(self, api_client, existing_photo_id):
        response = api_client.post(
            f"{PhotoHelpers.ENDPOINT}/{existing_photo_id}",
            data={"_method": "patch"},
            files=PhotoHelpers.build_photo_files(PhotoHelpers.PHOTO_SMALL_JPG),
            use_auth_headers=False,
        )
        assert response.status_code == 403, \
            f"Expected 403, got {response.status_code}: {response.text[:500]}"
    
    # PATCH without Token header (other headers present), expects 401 Unauthorized
    def test_update_photo_without_token(self, api_client, existing_photo_id):
        response = api_client.patch_crew_member_photo_without_token(
            existing_photo_id,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 401, \
            f"Expected 401, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "unauthorized"
        assert body.get("error") == (
            "Missing or invalid authentication. Please authenticate to access this resource."
        )
    
    # PATCH with invalid Token header, expects 401 Unauthorized
    def test_update_photo_with_invalid_token(self, api_client, existing_photo_id):
        response = api_client.patch_crew_member_photo_with_invalid_token(
            existing_photo_id,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 401, \
            f"Expected 401, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "api_token_invalid"
        assert body.get("error") == (
            "Missing or invalid authentication. Please authenticate to access this resource."
        )
    
    # PATCH without photo file, expects 500 Internal Server Error
    def test_update_photo_without_photo_file(self, api_client, existing_photo_id):
        response = api_client.patch_crew_member_photo_without_file(existing_photo_id)
        assert response.status_code == 500, \
            f"Expected 500, got {response.status_code}: {response.text}"
    
    # POST with _method patch and no file, expects 500 Internal Server Error
    def test_update_photo_with_empty_request_body(self, api_client, existing_photo_id):
        response = api_client.post(
            f"{PhotoHelpers.ENDPOINT}/{existing_photo_id}",
            data={"_method": "patch"},
        )
        assert response.status_code == 500, \
            f"Expected 500, got {response.status_code}: {response.text}"
    
    # File larger than allowed maximum, expects 422 Unprocessable Entity
    def test_update_photo_exceeding_size_limit(
        self, api_client, existing_photo_id, api_config
    ):
        photo_bytes = PhotoHelpers.load_photo(PhotoHelpers.FILE_TOO_LARGE)
        size_mb = round(len(photo_bytes) / 1_000_000, 2)
        max_mb = api_config.MAX_PHOTO_SIZE_BYTES // 1_000_000
        expected_error = (
            f"The file is too large ({size_mb:.2f} MB). "
            f"Allowed maximum size is {max_mb} MB."
        )
        response = api_client.patch_crew_member_photo(
            existing_photo_id,
            PhotoHelpers.FILE_TOO_LARGE
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "too-large-error"
        assert body.get("error") == expected_error
    
    # Non-integer photo id in URL path, expects 500 Internal Server Error
    def test_update_photo_with_invalid_photo_id_format(self, api_client):
        response = api_client.patch_crew_member_photo(
            "invalid_id",
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 500, \
            f"Expected 500, got {response.status_code}: {response.text}"
    
    # Photo id does not exist, expects 404 Not Found
    def test_update_nonexistent_photo(self, api_client):
        response = api_client.patch_crew_member_photo(
            999999999,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "not-found"
        assert body.get("error") == "Resource not found."
    
    # Photo belongs to another captain's crew member, expects 403 Forbidden
    def test_update_photo_not_owned_by_captain(self, api_client, api_config):
        photo_id = PhotoHelpers.get_existing_photo_id(
            api_client, api_config.OTHER_CAPTAIN_CREW_MEMBER
        )
        response = api_client.patch_crew_member_photo(
            photo_id,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 403, \
            f"Expected 403, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "access-denied"
        assert body.get("error") == (
            "Access denied. Please ensure you are authorized to access this resource."
        )
    
    # Non-image file as photo, expects 422 Unprocessable Entity
    def test_update_photo_with_non_image_file(self, api_client, existing_photo_id):
        response = api_client.patch_crew_member_photo(
            existing_photo_id,
            PhotoHelpers.FILE_TEXT
        )
        assert response.status_code == 422, \
            f"Expected 422, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "invalid-mime-type-error"
        assert body.get("error") == "This file is not a valid image."
    
    # Negative photo id, expects 404 Not Found
    def test_update_photo_with_negative_id(self, api_client):
        response = api_client.patch_crew_member_photo(
            -1,
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 404, \
            f"Expected 404, got {response.status_code}: {response.text}"
        body = response.json()
        assert body.get("id") == "not-found"
        assert body.get("error") == "Resource not found."
    
    # Malicious string as photo id in path, expects 400 Bad Request
    def test_update_photo_sql_injection_in_id(self, api_client):
        response = api_client.patch_crew_member_photo(
            "1; DROP TABLE photos;--",
            PhotoHelpers.PHOTO_SMALL_JPG
        )
        assert response.status_code == 400, \
            f"Expected 400, got {response.status_code}: {response.text[:500]}"
