# FishingBooker API Tests - Crew Member Photos

Automated tests for the `/crew_member_photos` API endpoint on the FishingBooker platform.

## Project structure

```
FishingBooker/
├── .env                     # Configuration (not committed to git)
├── .env.example             # Configuration example
├── conftest.py              # Pytest fixtures and configuration
├── pytest.ini               # Pytest settings
├── requirements.txt         # Python dependencies
├── .github/
│   └── workflows/
│       └── tests.yml        # GitHub Actions (manual test runs)
├── helpers/
│   └── photo_helpers.py     # Helpers for photo operations
├── test_data/               # Test images
└── tests/
    ├── test_get_crew_member_photos.py
    ├── test_post_crew_member_photos.py
    ├── test_patch_crew_member_photos.py
    └── test_delete_crew_member_photos.py
```

## Installation

1. Virtual environment — create:

```bash
python -m venv venv
```

Activate on **macOS / Linux**:

```bash
source venv/bin/activate
```

Activate on **Windows** (Command Prompt):

```bash
venv\Scripts\activate
```

2. Dependencies:
```bash
pip install -r requirements.txt
```

3. Configuration — copy the example file, then edit `.env` with your credentials:

```bash
cp .env.example .env
```

## Running tests

```bash
pytest                                          # all tests
pytest tests/test_get_crew_member_photos.py     # GET only
pytest tests/test_post_crew_member_photos.py    # POST only
pytest tests/test_patch_crew_member_photos.py   # PATCH only
pytest tests/test_delete_crew_member_photos.py  # DELETE only
pytest -k "Positive"                            # positive cases only
pytest -k "Negative"                            # negative cases only
pytest --html=report.html                       # HTML report
```

For what each test covers, open the modules under `tests/`.

## GitHub Actions

The workflow **Tests** (`.github/workflows/tests.yml`) runs the same pytest suite on GitHub-hosted runners. It is triggered manually only: **Actions** -> **Tests** -> **Run workflow**.

Configure these **repository secrets** (Settings -> Secrets and variables -> Actions) with the same values you use in `.env`:

`BASE_URL`, `BASIC_AUTH_USER`, `BASIC_AUTH_PASS`, `X_DEVICE_ID`, `X_APPLICATION`, `X_DEVICE`, `TOKEN`, `USER_AGENT`
