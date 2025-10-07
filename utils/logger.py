"""
Logger utility for API Test Suite
Handles all logging operations with proper error handling
"""
import logging
import json
from datetime import datetime


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api_test.log', mode='w'),
        logging.StreamHandler()  # Also output to console
    ]
)

logger = logging.getLogger(__name__)


def log_response(response):
    """
    Log API response details with error handling.
    
    Args:
        response: requests.Response object
    """
    try:
        logger.info(f"Request URL: {response.url}")
        logger.info(f"Status Code: {response.status_code}")
        logger.info(f"Response Time: {response.elapsed.total_seconds():.3f}s")
        
        # Safely handle response body
        try:
            response_json = response.json()
            # Log first 500 characters of JSON response
            response_str = json.dumps(response_json, indent=2)[:500]
            logger.info(f"Response Body: {response_str}")
        except json.JSONDecodeError:
            logger.warning(f"Non-JSON response: {response.text[:200]}")
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            
    except Exception as e:
        logger.error(f"Error logging response: {e}")


def log_test_start(test_name):
    """Log the start of a test."""
    logger.info(f"\n{'='*60}")
    logger.info(f"Starting test: {test_name}")
    logger.info(f"{'='*60}")


def log_test_end(test_name, status):
    """
    Log the end of a test.
    
    Args:
        test_name: Name of the test
        status: 'PASSED' or 'FAILED'
    """
    logger.info(f"Test {test_name}: {status}")
    logger.info(f"{'='*60}\n")


def log_error(error_message, exception=None):
    """
    Log error messages with optional exception details.
    
    Args:
        error_message: Error description
        exception: Optional exception object
    """
    logger.error(error_message)
    if exception:
        logger.error(f"Exception details: {str(exception)}")


def log_performance_metric(endpoint, response_time):
    """
    Log performance metrics for specific endpoints.
    
    Args:
        endpoint: API endpoint being tested
        response_time: Response time in seconds
    """
    logger.info(f"Performance - {endpoint}: {response_time:.3f}s")