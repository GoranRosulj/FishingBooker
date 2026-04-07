import os
import pytest
import requests
from requests.auth import HTTPBasicAuth
from dotenv import load_dotenv
from helpers.photo_helpers import PhotoHelpers

load_dotenv()


class APIConfig:
    BASE_URL = os.getenv("BASE_URL")
    BASIC_AUTH_USER = os.getenv("BASIC_AUTH_USER")
    BASIC_AUTH_PASS = os.getenv("BASIC_AUTH_PASS")
    
    HEADERS = {
        "X-Device-Id": os.getenv("X_DEVICE_ID"),
        "X-Application": os.getenv("X_APPLICATION"),
        "X-Device": os.getenv("X_DEVICE"),
        "Token": os.getenv("TOKEN"),
        "User-Agent": os.getenv("USER_AGENT")
    }
    
    CREW_MEMBER_WITH_PHOTO_1 = 3333
    CREW_MEMBER_WITH_PHOTO_2 = 3334
    CREW_MEMBER_WITHOUT_PHOTO_1 = 3335
    CREW_MEMBER_WITHOUT_PHOTO_2 = 3336
    OTHER_CAPTAIN_CREW_MEMBER = 3000
    
    MAX_PHOTO_SIZE_BYTES = 8000000


@pytest.fixture
def api_config():
    return APIConfig()


@pytest.fixture
def api_base_url():
    return APIConfig.BASE_URL


@pytest.fixture
def basic_auth():
    return HTTPBasicAuth(APIConfig.BASIC_AUTH_USER, APIConfig.BASIC_AUTH_PASS)


@pytest.fixture
def auth_headers():
    return APIConfig.HEADERS.copy()


@pytest.fixture
def headers_without_token():
    headers = APIConfig.HEADERS.copy()
    del headers["Token"]
    return headers


@pytest.fixture
def headers_with_invalid_token():
    headers = APIConfig.HEADERS.copy()
    headers["Token"] = "invalid_token_12345"
    return headers


@pytest.fixture
def api_client(api_base_url, basic_auth, auth_headers):
    class APIClient:
        def __init__(self):
            self.base_url = api_base_url
            self.auth = basic_auth
            self.headers = auth_headers
        
        def get(self, endpoint, params=None, headers=None, use_auth_headers=True):
            url = f"{self.base_url}{endpoint}"
            request_headers = self.headers.copy() if use_auth_headers else {}
            if headers:
                request_headers.update(headers)
            return requests.get(url, params=params, headers=request_headers, auth=self.auth)
        
        def get_photos(self, crew_member_id):
            url = f"{self.base_url}/crew_member_photos"
            params = {"crew_member_id": str(crew_member_id)}
            return requests.get(url, params=params, headers=self.headers, auth=self.auth)
        
        def get_photos_without_token(self, crew_member_id):
            url = f"{self.base_url}/crew_member_photos"
            params = {"crew_member_id": str(crew_member_id)}
            headers = self.headers.copy()
            del headers["Token"]
            return requests.get(url, params=params, headers=headers, auth=self.auth)
        
        def post(self, endpoint, data=None, files=None, headers=None, use_auth_headers=True):
            url = f"{self.base_url}{endpoint}"
            request_headers = self.headers.copy() if use_auth_headers else {}
            if headers:
                request_headers.update(headers)
            return requests.post(url, data=data, files=files, headers=request_headers, auth=self.auth)
        
        def delete(self, photo_id):
            url = f"{self.base_url}/crew_member_photos/{photo_id}"
            return requests.delete(url, headers=self.headers, auth=self.auth)
        
        def delete_without_token(self, photo_id):
            url = f"{self.base_url}/crew_member_photos/{photo_id}"
            headers = self.headers.copy()
            del headers["Token"]
            return requests.delete(url, headers=headers, auth=self.auth)
        
        def delete_with_invalid_token(self, photo_id):
            url = f"{self.base_url}/crew_member_photos/{photo_id}"
            headers = self.headers.copy()
            headers["Token"] = "invalid_token_12345"
            return requests.delete(url, headers=headers, auth=self.auth)
        
        def post_crew_member_photo(self, crew_member_id, filename):
            url = f"{self.base_url}/crew_member_photos"
            files = PhotoHelpers.build_photo_files(filename)
            data = {"crew_member_id": str(crew_member_id)}
            return requests.post(url, data=data, files=files, headers=self.headers, auth=self.auth)
        
        def post_crew_member_photo_without_token(self, crew_member_id, filename):
            url = f"{self.base_url}/crew_member_photos"
            files = PhotoHelpers.build_photo_files(filename)
            data = {"crew_member_id": str(crew_member_id)}
            headers = self.headers.copy()
            del headers["Token"]
            return requests.post(url, data=data, files=files, headers=headers, auth=self.auth)
        
        def post_crew_member_photo_with_invalid_token(self, crew_member_id, filename):
            url = f"{self.base_url}/crew_member_photos"
            files = PhotoHelpers.build_photo_files(filename)
            data = {"crew_member_id": str(crew_member_id)}
            headers = self.headers.copy()
            headers["Token"] = "invalid_token_12345"
            return requests.post(url, data=data, files=files, headers=headers, auth=self.auth)
        
        def patch_crew_member_photo(self, photo_id, filename):
            url = f"{self.base_url}/crew_member_photos/{photo_id}"
            files = PhotoHelpers.build_photo_files(filename)
            data = {"_method": "patch"}
            return requests.post(url, data=data, files=files, headers=self.headers, auth=self.auth)
        
        def patch_crew_member_photo_without_token(self, photo_id, filename):
            url = f"{self.base_url}/crew_member_photos/{photo_id}"
            files = PhotoHelpers.build_photo_files(filename)
            data = {"_method": "patch"}
            headers = self.headers.copy()
            del headers["Token"]
            return requests.post(url, data=data, files=files, headers=headers, auth=self.auth)
        
        def patch_crew_member_photo_with_invalid_token(self, photo_id, filename):
            url = f"{self.base_url}/crew_member_photos/{photo_id}"
            files = PhotoHelpers.build_photo_files(filename)
            data = {"_method": "patch"}
            headers = self.headers.copy()
            headers["Token"] = "invalid_token_12345"
            return requests.post(url, data=data, files=files, headers=headers, auth=self.auth)
        
        def patch_crew_member_photo_without_file(self, photo_id):
            url = f"{self.base_url}/crew_member_photos/{photo_id}"
            data = {"_method": "patch"}
            return requests.post(url, data=data, headers=self.headers, auth=self.auth)
    
    return APIClient()


@pytest.fixture
def crew_member_with_photo():
    return APIConfig.CREW_MEMBER_WITH_PHOTO_1


@pytest.fixture
def crew_member_without_photo():
    return APIConfig.CREW_MEMBER_WITHOUT_PHOTO_1


'''
Restores initial state after all tests complete
# 3333, 3334 - should HAVE photos
# 3335, 3336 - should NOT have photos
'''
@pytest.fixture(scope="session", autouse=True)
def restore_initial_state(request):
    yield
    
    auth = HTTPBasicAuth(APIConfig.BASIC_AUTH_USER, APIConfig.BASIC_AUTH_PASS)
    headers = APIConfig.HEADERS.copy()
    base_url = APIConfig.BASE_URL
    
    class CleanupClient:
        def get_photos(self, crew_member_id):
            return requests.get(f"{base_url}/crew_member_photos", params={"crew_member_id": str(crew_member_id)}, headers=headers, auth=auth)
        
        def post_crew_member_photo(self, crew_member_id, filename):
            files = PhotoHelpers.build_photo_files(filename)
            data = {"crew_member_id": str(crew_member_id)}
            return requests.post(
                f"{base_url}/crew_member_photos",
                data=data,
                files=files,
                headers=headers,
                auth=auth
            )
        
        def delete(self, photo_id):
            return requests.delete(f"{base_url}/crew_member_photos/{photo_id}", headers=headers, auth=auth)
    
    client = CleanupClient()
    
    for crew_id in [APIConfig.CREW_MEMBER_WITHOUT_PHOTO_1, APIConfig.CREW_MEMBER_WITHOUT_PHOTO_2]:
        PhotoHelpers.delete_existing_photo(client, crew_id)
    
    for crew_id in [APIConfig.CREW_MEMBER_WITH_PHOTO_1, APIConfig.CREW_MEMBER_WITH_PHOTO_2]:
        PhotoHelpers.get_or_create_photo(client, crew_id)
