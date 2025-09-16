import unittest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.chatbot.query_processor import QueryProcessor
from src.data.database_manager import DatabaseManager

class TestChatbot(unittest.TestCase):
    
    def setUp(self):
        """Set up test fixtures"""
        self.query_processor = QueryProcessor()
        self.db_manager = DatabaseManager()
    
    def test_query_processor_initialization(self):
        """Test if query processor initializes correctly"""
        self.assertIsNotNone(self.query_processor)
        self.assertIsNotNone(self.query_processor.location_patterns)
    
    def test_intent_detection(self):
        """Test intent detection"""
        test_cases = [
            ("What is the status of Maharashtra?", "status"),
            ("Show me historical data for Tamil Nadu", "historical"),
            ("Compare Gujarat and Rajasthan", "comparison"),
            ("Export data for Punjab", "export")
        ]
        
        for query, expected_intent in test_cases:
            result = self.query_processor.process_query(query)
            self.assertEqual(result['intent'], expected_intent)
    
    def test_location_extraction(self):
        """Test location extraction"""
        query = "What is the groundwater status of Maharashtra?"
        result = self.query_processor.process_query(query)
        
        self.assertIn('Maharashtra', result['locations']['states'])
    
    def test_time_range_extraction(self):
        """Test time range extraction"""
        query = "Show me data from 2020 to 2023"
        result = self.query_processor.process_query(query)
        
        self.assertEqual(result['time_range']['start_year'], 2020)
        self.assertEqual(result['time_range']['end_year'], 2023)
    
    def tearDown(self):
        """Clean up test fixtures"""
        self.db_manager.close()

if __name__ == '__main__':
    unittest.main()
