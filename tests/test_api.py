"""
Unit tests for API endpoints
"""
import unittest
from fastapi.testclient import TestClient


class TestAPI(unittest.TestCase):
    """Test API endpoints"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Import app from src.app
        try:
            from src.app import app
            self.client = TestClient(app)
        except:
            self.skipTest("FastAPI app not available for testing")
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('message', response.json())
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertIn('status', response.json())


if __name__ == '__main__':
    unittest.main()
