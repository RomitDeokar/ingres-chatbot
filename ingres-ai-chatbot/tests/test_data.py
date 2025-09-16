import unittest
import sys
import os
import pandas as pd

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data.database_manager import DatabaseManager
from config.database import create_sample_data

class TestData(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.db_manager = DatabaseManager()
    
    def test_database_connection(self):
        """Test database connection"""
        self.assertIsNotNone(self.db_manager)
        self.assertIsNotNone(self.db_manager.session)
    
    def test_get_summary_data(self):
        """Test getting summary data"""
        data = self.db_manager.get_summary_data()
        self.assertIsInstance(data, pd.DataFrame)
    
    def test_get_state_data(self):
        """Test getting state-specific data"""
        data = self.db_manager.get_state_data('Maharashtra')
        self.assertIsInstance(data, pd.DataFrame)
    
    def test_get_statistics(self):
        """Test getting statistics"""
        stats = self.db_manager.get_statistics()
        self.assertIsInstance(stats, dict)
        self.assertIn('total_assessments', stats)
    
    def test_search_locations(self):
        """Test location search"""
        results = self.db_manager.search_locations('Mah')
        self.assertIsInstance(results, dict)
        self.assertIn('states', results)
        self.assertIn('districts', results)
        self.assertIn('blocks', results)
    
    def tearDown(self):
        """Clean up test fixtures"""
        self.db_manager.close()

if __name__ == '__main__':
    unittest.main()
