"""
PPE (Personal Protective Equipment) Detector
Specialized detection for safety gear compliance
"""

import numpy as np
from typing import List, Dict, Tuple, Any
import sys
from pathlib import Path

# Add src directory to path for absolute imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from detection.detector import ObjectDetector
from utils.logger import Logger


logger = Logger.get_logger(__name__)


class PPEDetector:
    """Detect and analyze PPE compliance"""
    
    PPE_CLASSES = ['hardhat', 'vest', 'safety_shoes']
    REQUIRED_PPE = {'hardhat', 'vest'}  # Minimum required PPE for workers
    
    def __init__(self, detector: ObjectDetector):
        """
        Initialize PPE detector
        
        Args:
            detector: ObjectDetector instance
        """
        self.detector = detector
        logger.info("PPEDetector initialized")
    
    def analyze_worker_ppe(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze PPE compliance for workers
        
        Args:
            detections: List of detections
            
        Returns:
            List of worker analysis with PPE status
        """
        # Get person and PPE detections
        persons = [d for d in detections if d['class_name'] == 'person']
        ppe_items = [d for d in detections if d['class_name'] in self.PPE_CLASSES]
        
        worker_analysis = []
        
        for person in persons:
            # Calculate PPE coverage
            person_bbox = person['bbox']
            nearby_ppe = self._find_nearby_ppe(person_bbox, ppe_items)
            
            ppe_status = {
                'person_id': id(person),
                'person_bbox': person_bbox,
                'person_confidence': person['confidence'],
                'detected_ppe': nearby_ppe,
                'has_hardhat': any(p['class_name'] == 'hardhat' for p in nearby_ppe),
                'has_vest': any(p['class_name'] == 'vest' for p in nearby_ppe),
                'has_safety_shoes': any(p['class_name'] == 'safety_shoes' for p in nearby_ppe),
                'is_compliant': self._is_ppe_compliant(nearby_ppe),
                'missing_ppe': self._get_missing_ppe(nearby_ppe)
            }
            
            worker_analysis.append(ppe_status)
        
        return worker_analysis
    
    def _find_nearby_ppe(self, person_bbox: List[float], 
                        ppe_items: List[Dict[str, Any]], 
                        distance_threshold: float = 150) -> List[Dict[str, Any]]:
        """
        Find PPE items near a person
        
        Args:
            person_bbox: Person bounding box
            ppe_items: List of PPE detections
            distance_threshold: Maximum distance threshold
            
        Returns:
            List of nearby PPE items
        """
        x1, y1, x2, y2 = person_bbox
        person_center = ((x1 + x2) / 2, (y1 + y2) / 2)
        
        nearby_ppe = []
        
        for ppe in ppe_items:
            ppe_x1, ppe_y1, ppe_x2, ppe_y2 = ppe['bbox']
            ppe_center = ((ppe_x1 + ppe_x2) / 2, (ppe_y1 + ppe_y2) / 2)
            
            # Calculate distance
            distance = np.sqrt((person_center[0] - ppe_center[0])**2 + 
                             (person_center[1] - ppe_center[1])**2)
            
            if distance < distance_threshold:
                nearby_ppe.append(ppe)
        
        return nearby_ppe
    
    def _is_ppe_compliant(self, nearby_ppe: List[Dict[str, Any]]) -> bool:
        """Check if PPE is compliant with minimum requirements"""
        ppe_classes = {p['class_name'] for p in nearby_ppe}
        return self.REQUIRED_PPE.issubset(ppe_classes)
    
    def _get_missing_ppe(self, nearby_ppe: List[Dict[str, Any]]) -> List[str]:
        """Get list of missing required PPE"""
        present_ppe = {p['class_name'] for p in nearby_ppe}
        return list(self.REQUIRED_PPE - present_ppe)
    
    def generate_ppe_report(self, worker_analysis: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate PPE compliance report
        
        Args:
            worker_analysis: List of worker PPE analysis
            
        Returns:
            Compliance report
        """
        total_workers = len(worker_analysis)
        compliant_workers = sum(1 for w in worker_analysis if w['is_compliant'])
        
        violation_details = []
        for worker in worker_analysis:
            if not worker['is_compliant']:
                violation_details.append({
                    'worker_id': worker['person_id'],
                    'missing_ppe': worker['missing_ppe'],
                    'detected_ppe': [p['class_name'] for p in worker['detected_ppe']]
                })
        
        return {
            'total_workers': total_workers,
            'compliant_workers': compliant_workers,
            'non_compliant_workers': total_workers - compliant_workers,
            'compliance_rate': compliant_workers / total_workers if total_workers > 0 else 0,
            'violation_details': violation_details
        }
