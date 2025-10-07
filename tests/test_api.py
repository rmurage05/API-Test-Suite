"""
API Test Suite - Main Testing Module
Tests various API endpoints with comprehensive validation
"""
import requests
import pytest
import time
import json
from unittest.mock import Mock, patch, MagicMock
from utils.logger import log_response
from utils.db_manager import DatabaseManager

# API Configuration
BASE_URL = "https://jsonplaceholder.typicode.com"

ENDPOINTS = {
    "posts": "/posts",
    "users": "/users",
    "comments": "/comments"
}


@pytest.mark.parametrize("endpoint", ENDPOINTS.values())
def test_api_response_status(endpoint, db_manager):
    """Test if API endpoints return a successful response."""
    response = requests.get(BASE_URL + endpoint)
    log_response(response)
    db_manager.log_api_response(response)
    assert response.status_code == 200, f"Failed at {endpoint}, Status Code: {response.status_code}"


@pytest.mark.parametrize("endpoint", ENDPOINTS.values())
def test_api_json_format(endpoint, db_manager):
    """Test if API responses are in JSON format."""
    response = requests.get(BASE_URL + endpoint)
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.headers["Content-Type"].startswith("application/json"), "Response is not JSON"
    
    try:
        data = response.json()
        assert isinstance(data, (dict, list)), "Response JSON format is incorrect"
    except json.JSONDecodeError:
        pytest.fail("Response is not valid JSON")


@pytest.mark.parametrize("endpoint", ENDPOINTS.values())
def test_api_response_time(endpoint, db_manager):
    """Test API response time to ensure performance standards."""
    start_time = time.time()
    response = requests.get(BASE_URL + endpoint)
    duration = time.time() - start_time
    
    log_response(response)
    db_manager.log_api_response(response, duration)
    
    assert duration < 3.0, f"Response time too slow: {duration:.2f}s (threshold: 3.0s)"
    assert response.status_code == 200


def test_create_post(db_manager):
    """Test creating a new post via POST request."""
    new_post = {
        "title": "Test Post",
        "body": "This is a test post body",
        "userId": 1
    }
    
    response = requests.post(f"{BASE_URL}/posts", json=new_post)
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 201, "Post creation failed"
    
    data = response.json()
    assert data["title"] == new_post["title"], "Title mismatch"
    assert data["body"] == new_post["body"], "Body mismatch"
    assert "id" in data, "Missing post ID in response"


def test_update_post(db_manager):
    """Test updating an existing post via PUT request."""
    updated_post = {
        "title": "Updated Title",
        "body": "Updated body content",
        "userId": 1
    }
    
    response = requests.put(f"{BASE_URL}/posts/1", json=updated_post)
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 200, "Post update failed"
    data = response.json()
    assert data["title"] == updated_post["title"]


def test_delete_post(db_manager):
    """Test deleting a post via DELETE request."""
    response = requests.delete(f"{BASE_URL}/posts/1")
    log_response(response)
    
    assert response.status_code == 200, "Post deletion failed"


def test_pagination(db_manager):
    """Test API pagination functionality."""
    response = requests.get(f"{BASE_URL}/posts?_limit=10&_page=2")
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 200
    data = response.json()
    
    assert isinstance(data, list), "Expected list response"
    assert len(data) <= 10, "Pagination limit not respected"


def test_single_resource_retrieval(db_manager):
    """Test retrieving a single resource by ID."""
    response = requests.get(f"{BASE_URL}/posts/1")
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 200
    data = response.json()
    
    assert "id" in data
    assert data["id"] == 1


def test_resource_not_found(db_manager):
    """Test API response for non-existent resource."""
    response = requests.get(f"{BASE_URL}/posts/99999")
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 404, "Expected 404 for non-existent resource"


def test_nested_resource(db_manager):
    """Test nested resource endpoints."""
    response = requests.get(f"{BASE_URL}/posts/1/comments")
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list), "Expected list of comments"


# Mocking Tests
def test_api_with_mock_success():
    """Test API behavior with mocked successful response."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": 1,
        "title": "Test Post",
        "body": "Test body",
        "userId": 1
    }
    mock_response.headers = {"Content-Type": "application/json"}
    mock_response.elapsed = MagicMock()
    mock_response.elapsed.total_seconds.return_value = 0.5
    
    with patch('requests.get', return_value=mock_response):
        response = requests.get(f"{BASE_URL}/posts/1")
        assert response.status_code == 200
        assert response.json()["id"] == 1


def test_api_with_mock_failure():
    """Test API behavior with mocked error response."""
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.json.return_value = {"error": "Internal Server Error"}
    
    with patch('requests.get', return_value=mock_response):
        response = requests.get(f"{BASE_URL}/posts/1")
        assert response.status_code == 500


def test_api_with_mock_timeout():
    """Test handling of API timeout scenarios."""
    with patch('requests.get', side_effect=requests.Timeout):
        with pytest.raises(requests.Timeout):
            requests.get(f"{BASE_URL}/posts", timeout=1)


def test_api_with_mock_connection_error():
    """Test handling of connection errors."""
    with patch('requests.get', side_effect=requests.ConnectionError):
        with pytest.raises(requests.ConnectionError):
            requests.get(f"{BASE_URL}/posts")


def test_api_with_mock_invalid_json():
    """Test handling of invalid JSON responses."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.side_effect = json.JSONDecodeError("Invalid JSON", "", 0)
    mock_response.text = "Not valid JSON"
    
    with patch('requests.get', return_value=mock_response):
        response = requests.get(f"{BASE_URL}/posts/1")
        assert response.status_code == 200
        with pytest.raises(json.JSONDecodeError):
            response.json()


# Performance and Load Testing
def test_concurrent_requests(db_manager):
    """Test API performance under multiple concurrent requests."""
    import concurrent.futures
    
    def make_request():
        response = requests.get(f"{BASE_URL}/posts/1")
        return response.status_code
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(make_request) for _ in range(10)]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    
    assert all(status == 200 for status in results), "Some concurrent requests failed"


def test_request_headers(db_manager):
    """Test that API requests include proper headers."""
    headers = {"User-Agent": "API-Test-Suite/1.0"}
    response = requests.get(f"{BASE_URL}/posts", headers=headers)
    
    assert response.status_code == 200


def test_query_parameters(db_manager):
    """Test API filtering with query parameters."""
    response = requests.get(f"{BASE_URL}/posts", params={"userId": 1})
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Verify all posts belong to userId 1
    assert all(post["userId"] == 1 for post in data)


def test_patch_request(db_manager):
    """Test partial update using PATCH request."""
    patch_data = {"title": "Patched Title"}
    
    response = requests.patch(f"{BASE_URL}/posts/1", json=patch_data)
    log_response(response)
    db_manager.log_api_response(response)
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == patch_data["title"]


if __name__ == "__main__":
    pytest.main(["-v", "--tb=short", __file__])