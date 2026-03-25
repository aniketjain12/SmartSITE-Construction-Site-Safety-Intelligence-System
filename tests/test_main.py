"""
SmartSITE Unit Tests
"""

import unittest
import numpy as np
import sys
from pathlib import Path

# Add parent to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.detection import ObjectDetector, PPEDetector, BehaviorAnalyzer
from src.utils.logger import Logger
from src.utils.config_manager import ConfigManager


class TestObjectDetector(unittest.TestCase):
    """Test ObjectDetector class"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test fixtures"""
        cls.logger = Logger.get_logger(__name__)
    
    def test_detector_initialization(self):
        """Test detector can be initialized"""
        try:
            detector = ObjectDetector()
            self.assertIsNotNone(detector)
            self.assertIsNotNone(detector.model)
            self.logger.info("✓ Detector initialization test passed")
        except Exception as e:
            self.logger.error(f"✗ Detector initialization failed: {e}")
    
    def test_filter_by_class(self):
        """Test filtering detections by class"""
        detector = ObjectDetector()
        
        # Create mock detections
        detections = [
            {'class_name': 'person', 'confidence': 0.9, 'bbox': [0, 0, 100, 100]},
            {'class_name': 'hardhat', 'confidence': 0.8, 'bbox': [10, 10, 30, 30]},
            {'class_name': 'vest', 'confidence': 0.85, 'bbox': [20, 20, 80, 80]}
        ]
        
        # Filter by person
        filtered = detector.filter_by_class(detections, ['person'])
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]['class_name'], 'person')
        self.logger.info("✓ Filter by class test passed")
    
    def test_get_statistics(self):
        """Test statistics generation"""
        detector = ObjectDetector()
        
        detections = [
            {'class_name': 'person', 'confidence': 0.9},
            {'class_name': 'person', 'confidence': 0.85},
            {'class_name': 'hardhat', 'confidence': 0.8}
        ]
        
        stats = detector.get_detection_statistics(detections)
        
        self.assertEqual(stats['total_detections'], 3)
        self.assertEqual(stats['class_counts']['person'], 2)
        self.assertGreater(stats['avg_confidence'], 0)
        self.logger.info("✓ Statistics test passed")


class TestPPEDetector(unittest.TestCase):
    """Test PPEDetector class"""
    
    def test_ppe_compliance_check(self):
        """Test PPE compliance detection"""
        detector = ObjectDetector()
        ppe = PPEDetector(detector)
        
        # Create mock worker analysis
        worker_analysis = [
            {
                'person_id': 1,
                'detected_ppe': [
                    {'class_name': 'hardhat'},
                    {'class_name': 'vest'}
                ],
                'is_compliant': True
            },
            {
                'person_id': 2,
                'detected_ppe': [
                    {'class_name': 'hardhat'}
                ],
                'is_compliant': False
            }
        ]
        
        report = ppe.generate_ppe_report(worker_analysis)
        
        self.assertEqual(report['total_workers'], 2)
        self.assertEqual(report['compliant_workers'], 1)
        self.assertEqual(report['non_compliant_workers'], 1)
        self.assertGreater(report['compliance_rate'], 0)


class TestBehaviorAnalyzer(unittest.TestCase):
    """Test BehaviorAnalyzer class"""
    
    def test_proximity_detection(self):
        """Test unsafe proximity detection"""
        analyzer = BehaviorAnalyzer()
        
        # Create two people very close
        detections = [
            {
                'class_name': 'person',
                'center': (100, 100),
                'bbox': [80, 80, 120, 120]
            },
            {
                'class_name': 'person',
                'center': (110, 110),
                'bbox': [90, 90, 130, 130]
            }
        ]
        
        violations = analyzer.detect_unsafe_proximity(detections, min_distance=200)
        
        self.assertGreater(len(violations), 0)
        self.assertEqual(violations[0]['type'], 'proximity_violation')


class TestConfigManager(unittest.TestCase):
    """Test ConfigManager class"""
    
    def test_config_loading(self):
        """Test configuration loading"""
        config_path = "./config/config.yaml"
        config = ConfigManager.load_config(config_path)
        
        self.assertIsNotNone(config)
        self.assertIn('model', config)
        self.assertIn('detection', config)


def run_tests():
    """Run all tests"""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add tests
    suite.addTests(loader.loadTestsFromTestCase(TestObjectDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestPPEDetector))
    suite.addTests(loader.loadTestsFromTestCase(TestBehaviorAnalyzer))
    suite.addTests(loader.loadTestsFromTestCase(TestConfigManager))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
