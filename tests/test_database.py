"""
Database testing module
Tests for database logging and analysis functionality
"""
import pytest
import requests


BASE_URL = "https://reqres.in/api"


def test_database_logging(db_manager):
    """Verify that database logging is working correctly."""
    # Make a request to generate a log entry
    response = requests.get(f"{BASE_URL}/users")
    db_manager.log_api_response(response, response.elapsed.total_seconds())
    
    # Verify logs exist
    logs = db_manager.retrieve_all_logs()
    assert len(logs) > 0, "Database log should not be empty"


def test_retrieve_logged_responses(db_manager):
    """Test retrieval of logged API responses from the database."""
    # Make some requests
    for i in range(3):
        response = requests.get(f"{BASE_URL}/users?page={i+1}")
        db_manager.log_api_response(response, response.elapsed.total_seconds())
    
    logs = db_manager.retrieve_all_logs()
    assert len(logs) >= 3, "Should have at least 3 log entries"
    
    # Verify log structure
    for log in logs[:3]:
        assert len(log) >= 5, "Log entry should have at least 3 fields"
        assert log[2] in [200, 201, 404], "Status code should be valid HTTP status"


def test_status_code_filtering(db_manager):
    """Test filtering logs by status code."""
    # Make successful request
    response = requests.get(f"{BASE_URL}/users")
    db_manager.log_api_response(response)
    
    # Retrieve logs with status 200
    logs_200 = db_manager.retrieve_logs_by_status(200)
    assert len(logs_200) > 0, "Should have logs with status 200"
    
    for log in logs_200:
        assert log[2] == 200, "All filtered logs should have status 200"


def test_analyze_response_statuses(db_manager):
    """Test the response status analysis function."""
    # Generate some test data
    for _ in range(5):
        response = requests.get(f"{BASE_URL}/users")
        db_manager.log_api_response(response)
    
    # Test analysis
    distribution = db_manager.analyze_response_statuses()
    assert distribution is not None, "Analysis should return results"
    assert 200 in distribution, "Should have status 200 in distribution"


def test_performance_analysis(db_manager):
    """Test performance analysis functionality."""
    # Make some requests with timing
    for i in range(3):
        response = requests.get(f"{BASE_URL}/users?page={i+1}")
        db_manager.log_api_response(response, response.elapsed.total_seconds())
    
    # Run performance analysis (should not raise errors)
    db_manager.analyze_performance()


def test_get_statistics(db_manager):
    """Test getting overall statistics."""
    # Make some requests
    for i in range(5):
        response = requests.get(f"{BASE_URL}/users")
        db_manager.log_api_response(response, response.elapsed.total_seconds())
    
    stats = db_manager.get_statistics()
    
    assert stats is not None, "Statistics should be returned"
    assert stats["total_requests"] >= 5, "Should have at least 5 requests"
    assert stats["successful_requests"] >= 5, "Should have successful requests"
    assert 0 <= stats["success_rate"] <= 100, "Success rate should be between 0 and 100"


def test_failed_requests_retrieval(db_manager):
    """Test retrieving failed requests."""
    # This test will naturally have failures if 404 endpoints are tested
    failed = db_manager.get_failed_requests()
    
    # Should return a list (may be empty if no failures)
    assert isinstance(failed, list), "Should return a list"


def test_database_error_handling(db_manager):
    """Test database error handling with invalid data."""
    # Create a mock response object with missing attributes
    class MockResponse:
        url = "http://test.com"
        status_code = 200
        
        def json(self):
            raise ValueError("Test error")
    
    mock_response = MockResponse()
    
    # Should not raise exception due to error handling
    try:
        db_manager.log_api_response(mock_response)
    except Exception as e:
        pytest.fail(f"Database should handle errors gracefully: {e}")