from pathlib import Path


# Helper methods for crew member photo operations
class PhotoHelpers:
    
    ENDPOINT = "/crew_member_photos"
    TEST_DATA_DIR = Path(__file__).parent.parent / "test_data"
    
    # Valid photos
    PHOTO_SMALL_JPG = "test_photo_small.jpg"
    PHOTO_SMALL_PNG = "test_photo_small.png"
    PHOTO_MEDIUM_JPG = "test_photo_medium.jpg"
    PHOTO_LARGE_JPG = "test_photo_large.jpg"
    
    # Invalid files for negative tests
    FILE_TEXT = "test_file_text.txt"
    FILE_TOO_LARGE = "test_file_too_large.jpg"
    
    # Returns full path to a test photo file
    @staticmethod
    def get_photo_path(filename):
        return PhotoHelpers.TEST_DATA_DIR / filename
    
    # Content-Type for the multipart photo field, from file extension
    @staticmethod
    def get_content_type(filename):
        if filename.endswith(".jpg"):
            return "image/jpeg"
        elif filename.endswith(".png"):
            return "image/png"
        elif filename.endswith(".txt"):
            return "text/plain"
        return "application/octet-stream"
    
    # Loads a photo file and returns file bytes
    @staticmethod
    def load_photo(filename):
        filepath = PhotoHelpers.get_photo_path(filename)
        if not filepath.exists():
            raise FileNotFoundError(f"Test photo not found: {filepath}")
        with open(filepath, "rb") as f:
            return f.read()
    
    # Multipart files dict for requests (filename from test_data)
    @staticmethod
    def build_photo_files(filename):
        photo_bytes = PhotoHelpers.load_photo(filename)
        content_type = PhotoHelpers.get_content_type(filename)
        return {"photo": (filename, photo_bytes, content_type)}
    
    # Returns existing photo ID for a crew member, or None if not found
    @staticmethod
    def get_existing_photo_id(api_client, crew_member_id):
        response = api_client.get_photos(crew_member_id)
        if response.status_code == 200:
            return response.json()["data"]["id"]
        return None
    
    @staticmethod
    def delete_existing_photo(api_client, crew_member_id):
        photo_id = PhotoHelpers.get_existing_photo_id(api_client, crew_member_id)
        if photo_id:
            api_client.delete(photo_id)
            return True
        return False
    
    # Creates a photo for a crew member, returns photo ID or None
    @staticmethod
    def create_photo(api_client, crew_member_id, photo_file=None):
        filename = photo_file or PhotoHelpers.PHOTO_SMALL_JPG
        response = api_client.post_crew_member_photo(crew_member_id, filename)
        if response.status_code == 200:
            return response.json()["data"]["id"]
        return None
    
    # Returns existing photo ID or creates a new one
    @staticmethod
    def get_or_create_photo(api_client, crew_member_id, photo_file=None):
        existing_id = PhotoHelpers.get_existing_photo_id(api_client, crew_member_id)
        if existing_id:
            return existing_id
        return PhotoHelpers.create_photo(api_client, crew_member_id, photo_file)
