"""
Pytest configuration and fixtures for API Test Suite
"""
import pytest
from utils.db_manager import DatabaseManager


@pytest.fixture(scope="session")
def db_manager():
    """
    Create a database manager instance for the entire test session.
    Ensures proper setup and cleanup of database connections.
    """
    manager = DatabaseManager()
    manager.setup_database()
    
    yield manager
    
    # Cleanup: Analyze and close
    manager.analyze_response_statuses()
    manager.close()


@pytest.fixture(scope="function")
def clean_logs(db_manager):
    """Use this for tests that need a fresh database state."""
    db_manager.clear_logs()
    yield
    

def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "mock: marks tests that use mocking"
    )