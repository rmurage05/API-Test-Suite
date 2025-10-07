"""
Database Manager for API Test Suite
Handles all database operations for logging and analysis
"""
import sqlite3
import json
import logging
from collections import Counter
from datetime import datetime


class DatabaseManager:
    """Manages database operations for API test logging and analysis."""
    
    def __init__(self, db_name="api_test.db"):
        """Initialize database connection."""
        self.db_name = db_name
        self.connection = None
        self.cursor = None
        
    def setup_database(self):
        """Set up database connection and create tables."""
        try:
            self.connection = sqlite3.connect(self.db_name)
            self.cursor = self.connection.cursor()
            
            # Create main logs table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS api_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL,
                    status_code INTEGER NOT NULL,
                    response_time REAL,
                    response TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create performance metrics table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS performance_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    endpoint TEXT NOT NULL,
                    avg_response_time REAL,
                    total_requests INTEGER,
                    failed_requests INTEGER,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            self.connection.commit()
            logging.info("Database setup completed successfully")
            
        except sqlite3.Error as e:
            logging.error(f"Database setup error: {e}")
            raise
    
    def log_api_response(self, response, response_time=None):
        """
        Log API response to database.
        
        Args:
            response: requests.Response object
            response_time: Optional response time in seconds
        """
        try:
            # Safely extract response body
            try:
                response_body = json.dumps(response.json())[:500]
            except json.JSONDecodeError:
                response_body = response.text[:500]
            except Exception:
                response_body = "Unable to parse response"
            
            self.cursor.execute(
                """INSERT INTO api_logs (url, status_code, response_time, response) 
                   VALUES (?, ?, ?, ?)""",
                (response.url, response.status_code, response_time, response_body)
            )
            self.connection.commit()
            
        except sqlite3.Error as e:
            logging.error(f"Error logging response: {e}")
    
    def retrieve_all_logs(self):
        """Retrieve all API logs from database."""
        try:
            self.cursor.execute("SELECT * FROM api_logs ORDER BY timestamp DESC")
            logs = self.cursor.fetchall()
            return logs
        except sqlite3.Error as e:
            logging.error(f"Error retrieving logs: {e}")
            return []
    
    def retrieve_logs_by_status(self, status_code):
        """Retrieve logs filtered by status code."""
        try:
            self.cursor.execute(
                "SELECT * FROM api_logs WHERE status_code = ? ORDER BY timestamp DESC",
                (status_code,)
            )
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            logging.error(f"Error retrieving logs by status: {e}")
            return []
    
    def analyze_response_statuses(self):
        """Analyze and display status code distribution."""
        try:
            self.cursor.execute("SELECT status_code FROM api_logs")
            status_codes = [row[0] for row in self.cursor.fetchall()]
            
            if not status_codes:
                print("No status codes to analyze")
                return
            
            status_distribution = Counter(status_codes)
            
            print("\n" + "="*50)
            print("Status Code Distribution Analysis")
            print("="*50)
            
            for code, count in sorted(status_distribution.items()):
                percentage = (count / len(status_codes)) * 100
                print(f"Status {code}: {count} occurrences ({percentage:.1f}%)")
            
            print(f"\nTotal API Calls: {len(status_codes)}")
            print("="*50 + "\n")
            
            return status_distribution
            
        except sqlite3.Error as e:
            logging.error(f"Error analyzing status codes: {e}")
            return None
    
    def analyze_performance(self):
        """Analyze API performance metrics."""
        try:
            self.cursor.execute("""
                SELECT 
                    url,
                    AVG(response_time) as avg_time,
                    MIN(response_time) as min_time,
                    MAX(response_time) as max_time,
                    COUNT(*) as request_count
                FROM api_logs
                WHERE response_time IS NOT NULL
                GROUP BY url
            """)
            
            results = self.cursor.fetchall()
            
            if not results:
                print("No performance data available")
                return
            
            print("\n" + "="*70)
            print("API Performance Analysis")
            print("="*70)
            print(f"{'Endpoint':<40} {'Avg Time':<12} {'Min':<10} {'Max':<10}")
            print("-"*70)
            
            for row in results:
                endpoint = row[0].split('/')[-1] if '/' in row[0] else row[0]
                print(f"{endpoint:<40} {row[1]:.3f}s      {row[2]:.3f}s    {row[3]:.3f}s")
            
            print("="*70 + "\n")
            
        except sqlite3.Error as e:
            logging.error(f"Error analyzing performance: {e}")
    
    def get_failed_requests(self):
        """Retrieve all failed requests (status code >= 400)."""
        try:
            self.cursor.execute("""
                SELECT url, status_code, timestamp 
                FROM api_logs 
                WHERE status_code >= 400
                ORDER BY timestamp DESC
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            logging.error(f"Error retrieving failed requests: {e}")
            return []
    
    def clear_logs(self):
        """Clear all logs from the database."""
        try:
            self.cursor.execute("DELETE FROM api_logs")
            self.connection.commit()
            logging.info("All logs cleared from database")
        except sqlite3.Error as e:
            logging.error(f"Error clearing logs: {e}")
    
    def get_statistics(self):
        """Get overall statistics from logged data."""
        try:
            self.cursor.execute("""
                SELECT 
                    COUNT(*) as total_requests,
                    AVG(response_time) as avg_response_time,
                    COUNT(CASE WHEN status_code >= 400 THEN 1 END) as failed_requests,
                    COUNT(CASE WHEN status_code = 200 THEN 1 END) as successful_requests
                FROM api_logs
            """)
            
            result = self.cursor.fetchone()
            
            stats = {
                "total_requests": result[0],
                "avg_response_time": result[1],
                "failed_requests": result[2],
                "successful_requests": result[3],
                "success_rate": (result[3] / result[0] * 100) if result[0] > 0 else 0
            }
            
            return stats
            
        except sqlite3.Error as e:
            logging.error(f"Error getting statistics: {e}")
            return None
    
    def close(self):
        """Close database connection safely."""
        if self.connection:
            try:
                self.connection.close()
                logging.info("Database connection closed successfully")
            except sqlite3.Error as e:
                logging.error(f"Error closing database: {e}")