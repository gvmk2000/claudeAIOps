import unittest
from unittest.mock import patch, MagicMock
import os
import sys

# Add the parent directory to the Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from main import AIOpsDemo

class TestAIOpsDemo(unittest.TestCase):
    @patch('main.AIOpsDatabase')
    @patch('main.NetworkDataSimulator')
    @patch('main.AnomalyDetector')
    @patch('main.RemediationEngine')
    def setUp(self, MockRemediationEngine, MockAnomalyDetector, MockNetworkDataSimulator, MockAIOpsDatabase):
        """Set up the test environment before each test."""
        self.mock_db = MockAIOpsDatabase.return_value
        self.mock_simulator = MockNetworkDataSimulator.return_value
        self.mock_detector = MockAnomalyDetector.return_value
        self.mock_remediation = MockRemediationEngine.return_value
        
        self.demo = AIOpsDemo()

    def test_initialization(self):
        """Test if the AIOpsDemo class initializes correctly."""
        self.assertIsNotNone(self.demo.config)
        self.assertIsNotNone(self.demo.db)
        self.assertIsNotNone(self.demo.simulator)
        self.assertIsNotNone(self.demo.detector)
        self.assertIsNotNone(self.demo.remediation)

    def test_setup_demo_data(self):
        """Test the setup_demo_data method."""
        # Mock the methods called by setup_demo_data
        self.mock_simulator.generate_all_device_data.return_value = "mock_demo_data"
        self.mock_detector.train_model.return_value = "mock_training_results"
        
        # Call the method
        result = self.demo.setup_demo_data()
        
        # Assert that the mocked methods were called with the correct arguments
        self.mock_simulator.generate_all_device_data.assert_called_once_with(inject_anomalies=True)
        self.mock_db.insert_metrics.assert_called_once_with("mock_demo_data")
        self.mock_detector.train_model.assert_called_once_with("mock_demo_data", device_specific=True)
        self.mock_detector.save_models.assert_called_once()
        
        # Assert that the method returns the expected result
        self.assertEqual(result, "mock_demo_data")

if __name__ == '__main__':
    unittest.main()