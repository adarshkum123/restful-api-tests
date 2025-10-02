import pytest
import requests

BASE_URL = "https://api.restful-api.dev/objects"


@pytest.fixture(scope="module")
def create_object():
    """
    Fixture to create a test object before running the tests.
    - Sends a POST request with initial payload
    - Yields the created object (so tests can use its ID)
    - Cleans up by deleting the object after tests complete
    """
    payload = {
        "name": "Test Device",
        "data": {
            "color": "red",
            "weight": 100
        }
    }
    resp = requests.post(BASE_URL, json=payload)
    resp.raise_for_status()
    obj = resp.json()

    # Yield makes this usable in tests, then cleanup runs afterwards
    yield obj

    # Cleanup step: delete object after tests
    requests.delete(f"{BASE_URL}/{obj['id']}")


def test_patch_update_name(create_object):
    """
    Test Case: Update only the 'name' field using PATCH
    - Verifies the response status code is 200
    - Confirms 'id' remains the same
    - Ensures 'name' is updated correctly
    """
    obj_id = create_object["id"]
    patch_data = {"name": "Updated Device Name"}

    resp = requests.patch(f"{BASE_URL}/{obj_id}", json=patch_data)
    assert resp.status_code == 200

    body = resp.json()
    assert body["id"] == obj_id
    assert body["name"] == "Updated Device Name"


def test_patch_update_data_field(create_object):
    """
    Test Case: Update only one field inside the 'data' object (color)
    - Verifies status 200
    - Confirms 'data.color' is updated
    """
    obj_id = create_object["id"]
    patch_data = {"data": {"color": "blue"}}

    resp = requests.patch(f"{BASE_URL}/{obj_id}", json=patch_data)
    assert resp.status_code == 200

    body = resp.json()
    assert body["data"]["color"] == "blue"


def test_patch_update_multiple_data_fields(create_object):
    """
    Test Case: Update multiple fields inside the 'data' object
    - Verifies status 200
    - Ensures both 'color' and 'size' are updated
    """
    obj_id = create_object["id"]
    patch_data = {"data": {"color": "green", "size": "M"}}

    resp = requests.patch(f"{BASE_URL}/{obj_id}", json=patch_data)
    assert resp.status_code == 200

    body = resp.json()
    assert body["data"]["color"] == "green"
    assert body["data"]["size"] == "M"


def test_patch_name_and_data(create_object):
    """
    Test Case: Update both top-level 'name' and one field in 'data'
    - Verifies status 200
    - Confirms name and data.weight are updated
    """
    obj_id = create_object["id"]
    patch_data = {"name": "Combined Update", "data": {"weight": 120}}

    resp = requests.patch(f"{BASE_URL}/{obj_id}", json=patch_data)
    assert resp.status_code == 200

    body = resp.json()
    assert body["name"] == "Combined Update"
    assert body["data"]["weight"] == 120


def test_patch_invalid_field(create_object):
    """
    Test Case: Try to update with an invalid/unexpected field
    - API may either ignore the field or return 400
    - Accept either 200 (ignored) or 400 (rejected)
    """
    obj_id = create_object["id"]
    patch_data = {"unknownField": "somevalue"}

    resp = requests.patch(f"{BASE_URL}/{obj_id}", json=patch_data)
    assert resp.status_code in {200, 400}


def test_patch_empty_payload(create_object):
    """
    Test Case: Send an empty PATCH payload
    - Expected: API should return 400 (bad request)
    """
    obj_id = create_object["id"]

    resp = requests.patch(f"{BASE_URL}/{obj_id}", json={})
    assert resp.status_code == 400


def test_patch_invalid_id():
    """
    Test Case: Try to PATCH a non-existent object ID
    - Expected: API should return 404 (not found)
    """
    patch_data = {"name": "Will Fail"}

    resp = requests.patch(f"{BASE_URL}/9999999", json=patch_data)
    assert resp.status_code == 404
