# API Test Suite for Integration Testing

A comprehensive automated testing framework for API validation, performance monitoring, and integration testing. Built with Python, pytest, and SQLite for efficient test execution and detailed reporting.

## Features

- **Automated API Testing** - Parameterized tests for multiple endpoints
- **Mocking Framework** - Simulates API dependencies for isolated testing
- **Performance Monitoring** - Tracks response times and identifies bottlenecks
- **Database Logging** - Stores test results in SQLite for analysis
- **Status Code Analysis** - Generates reports on API reliability
- **Comprehensive Coverage** - GET, POST, PUT, DELETE request testing
- **Error Handling** - Graceful handling of timeouts and connection errors
- **Concurrent Testing** - Validates API behavior under load

## Quick Start

### Installation

1. Clone the repository:
```bash
git clone https://github.com/rmurage05/API-Test-Suite.git
cd API-Test-Suite
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

### Running Tests

Run all tests:
```bash
pytest -v
```

Run specific test file:
```bash
pytest tests/test_api.py -v
```

Run with coverage report:
```bash
pytest --cov=. --cov-report=html
```

Generate HTML test report:
```bash
pytest --html=report.html --self-contained-html
```

## Project Structure

```
API-Test-Suite/
├── tests/
│   ├── test_api.py          # Main API tests
│   └── test_database.py     # Database functionality tests
├── utils/
│   ├── db_manager.py        # Database operations
│   └── logger.py            # Logging utilities
├── conftest.py              # Pytest configuration & fixtures
├── requirements.txt         # Project dependencies
├── README.md               # Project documentation
└── api_test.log            # Generated log file
```

## Test Categories

### API Endpoint Testing
- Status code validation
- JSON format verification
- Response time monitoring
- Pagination testing
- CRUD operations (Create, Read, Update, Delete)

### Mocking & Simulation
- Successful response mocking
- Error response simulation
- Timeout handling
- Connection error testing

### Performance Testing
- Response time benchmarking
- Concurrent request handling
- Load testing capabilities

### Database Testing
- Log storage verification
- Data retrieval validation
- Performance analysis
- Statistical reporting

## Sample Output

### Status Code Distribution
```
==================================================
Status Code Distribution Analysis
==================================================
Status 200: 45 occurrences (90.0%)
Status 201: 3 occurrences (6.0%)
Status 404: 2 occurrences (4.0%)

Total API Calls: 50
==================================================
```

### Performance Analysis
```
======================================================================
API Performance Analysis
======================================================================
Endpoint                                 Avg Time     Min        Max
----------------------------------------------------------------------
users                                    0.234s       0.189s     0.456s
register                                 0.198s       0.167s     0.289s
======================================================================
```

## Configuration

### API Configuration
Update the `BASE_URL` in `tests/test_api.py`:
```python
BASE_URL = "https://your-api-endpoint.com/api"
```

### Database Configuration
Modify database name in `utils/db_manager.py`:
```python
DatabaseManager(db_name="your_database.db")
```

## Key Technologies

- **Python 3.x** - Core programming language
- **pytest** - Testing framework
- **requests** - HTTP library for API calls
- **SQLite** - Database for test logging
- **unittest.mock** - Mocking framework for isolation testing

## What This Project Demonstrates

- API testing best practices
- Test automation and CI/CD readiness
- Database integration and data persistence
- Performance monitoring and optimization
- Error handling and edge case coverage
- Mocking strategies for isolated unit testing
- Comprehensive test coverage and reporting

## Test Examples

### Basic API Test
```python
def test_api_response_status(endpoint, db_manager):
    response = requests.get(BASE_URL + endpoint)
    log_response(response)
    db_manager.log_api_response(response)
    assert response.status_code == 200
```

### Mocking Test
```python
def test_api_with_mock_success():
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"data": [...]}
    
    with patch('requests.get', return_value=mock_response):
        response = requests.get(f"{BASE_URL}/users")
        assert response.status_code == 200
```

### Performance Test
```python
def test_api_response_time(endpoint, db_manager):
    start_time = time.time()
    response = requests.get(BASE_URL + endpoint)
    duration = time.time() - start_time
    
    assert duration < 2.0, f"Response time: {duration:.2f}s"
```

## Analysis Features

The test suite provides built-in analysis tools:

1. **Status Code Distribution** - Understand API reliability patterns
2. **Performance Metrics** - Identify slow endpoints
3. **Failed Request Tracking** - Monitor error rates
4. **Success Rate Calculation** - Overall API health metrics

## Advanced Usage

### Running Specific Test Categories
```bash
# Run only integration tests
pytest -m integration

# Skip slow tests
pytest -m "not slow"

# Run only mock tests
pytest -m mock
```

### Generating Custom Reports
```bash
# Coverage report
pytest --cov=. --cov-report=term-missing

# JUnit XML report (for CI/CD)
pytest --junitxml=results.xml
```

## Contributing

Contributions are welcome! Feel free to submit pull requests or open issues for improvements.

## License

This project is open source and available for educational and professional use.

## Author

**Ryan K. Murage**
- GitHub: [@rmurage05](https://github.com/rmurage05)
- LinkedIn: [ryan-murage](https://www.linkedin.com/in/ryan-murage)

## Use Cases 

This testing framework is ideal for:
- API integration testing in microservices architecture
- Quality assurance and test automation
- Performance benchmarking and monitoring
- CI/CD pipeline integration
- Learning API testing best practices

---

**Note:** This project uses the [ReqRes API](https://reqres.in/) for demonstration purposes. You can easily adapt it to test any REST API by updating the base URL and endpoints.