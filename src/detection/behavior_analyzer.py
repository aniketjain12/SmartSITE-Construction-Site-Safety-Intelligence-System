"""
Behavior Analyzer - Detect unsafe behaviors and patterns
"""

import numpy as np
from typing import List, Dict, Any, Set
from collections import defaultdict
from datetime import datetime
import math
import sys
from pathlib import Path

# Add src directory to path for absolute imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import Logger


logger = Logger.get_logger(__name__)


class BehaviorAnalyzer:
    """Analyze worker behavior and detect unsafe patterns"""
    
    UNSAFE_BEHAVIORS = {
        'working_at_height_without_harness': 'Critical',
        'improper_ladder_use': 'High',
        'standing_in_blind_spot': 'High',
        'proximity_violation': 'Medium',
        'equipment_misuse': 'High',
        'congestion': 'Medium'
    }
    
    def __init__(self, min_frame_history: int = 30):
        """
        Initialize behavior analyzer
        
        Args:
            min_frame_history: Minimum frames to analyze for patterns
        """
        self.min_frame_history = min_frame_history
        self.tracking_history = defaultdict(list)
        logger.info("BehaviorAnalyzer initialized")
    
    def update_tracking(self, frame_num: int, detections: List[Dict[str, Any]]) -> None:
        """
        Update tracking history
        
        Args:
            frame_num: Current frame number
            detections: List of detections
        """
        # Simplified tracking - in production, use proper tracking algorithm (DeepSORT, etc.)
        person_detections = [d for d in detections if d['class_name'] == 'person']
        
        for person in person_detections:
            center = person['center']
            self.tracking_history[id(person)].append({
                'frame': frame_num,
                'position': center,
                'bbox': person['bbox']
            })
    
    def detect_unsafe_proximity(self, detections: List[Dict[str, Any]], 
                               min_distance: float = 150) -> List[Dict[str, Any]]:
        """
        Detect unsafe proximity between workers
        
        Args:
            detections: List of detections
            min_distance: Minimum safe distance in pixels
            
        Returns:
            List of proximity violations
        """
        persons = [d for d in detections if d['class_name'] == 'person']
        violations = []
        
        for i, person1 in enumerate(persons):
            for person2 in persons[i+1:]:
                center1 = np.array(person1['center'])
                center2 = np.array(person2['center'])
                distance = np.linalg.norm(center1 - center2)
                
                if distance < min_distance:
                    violations.append({
                        'type': 'proximity_violation',
                        'severity': 'Medium',
                        'distance': float(distance),
                        'persons': [person1['bbox'], person2['bbox']],
                        'message': f'Unsafe proximity detected ({distance:.0f}px < {min_distance}px)'
                    })
        
        return violations
    
    def detect_congestion(self, detections: List[Dict[str, Any]], 
                         window_size: int = 500, max_density: int = 3) -> List[Dict[str, Any]]:
        """
        Detect congestion areas
        
        Args:
            detections: List of detections
            window_size: Size of analysis window
            max_density: Maximum allowed density
            
        Returns:
            List of congestion alerts
        """
        persons = [d for d in detections if d['class_name'] == 'person']
        alerts = []
        
        if len(persons) > max_density:
            # Simple grid-based congestion detection
            grid_density = defaultdict(int)
            
            for person in persons:
                center_x, center_y = person['center']
                grid_x = int(center_x // window_size)
                grid_y = int(center_y // window_size)
                grid_density[(grid_x, grid_y)] += 1
            
            for grid_pos, density in grid_density.items():
                if density > max_density:
                    alerts.append({
                        'type': 'congestion',
                        'severity': 'Medium',
                        'grid_position': grid_pos,
                        'workers_in_area': density,
                        'message': f'Congestion detected: {density} workers in area'
                    })
        
        return alerts
    
    def analyze_movement_pattern(self, obj_id: Any) -> Dict[str, Any]:
        """
        Analyze movement pattern for an object
        
        Args:
            obj_id: Object tracking ID
            
        Returns:
            Movement analysis
        """
        if obj_id not in self.tracking_history or len(self.tracking_history[obj_id]) < self.min_frame_history:
            return {}
        
        history = self.tracking_history[obj_id]
        positions = np.array([h['position'] for h in history])
        
        # Calculate statistics
        if len(positions) >= 2:
            displacements = np.diff(positions, axis=0)
            distances = np.linalg.norm(displacements, axis=1)
            
            return {
                'total_distance': float(np.sum(distances)),
                'avg_speed': float(np.mean(distances)),
                'max_speed': float(np.max(distances)),
                'stationary': np.mean(distances) < 5,  # Less than 5 pixels average
                'direction': self._get_direction(positions[-1] - positions[0])
            }
        
        return {}
    
    def _get_direction(self, displacement: np.ndarray) -> str:
        """Get direction from displacement vector"""
        angle = math.atan2(displacement[1], displacement[0]) * 180 / math.pi
        
        if -45 <= angle <= 45:
            return 'right'
        elif 45 < angle <= 135:
            return 'down'
        elif 135 < angle or angle <= -135:
            return 'left'
        else:
            return 'up'
    
    def detect_anomalies(self, detections: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect behavioral anomalies
        
        Args:
            detections: List of detections
            
        Returns:
            List of anomalies detected
        """
        anomalies = []
        
        # Check for solo workers
        persons = [d for d in detections if d['class_name'] == 'person']
        if len(persons) == 1:
            anomalies.append({
                'type': 'solo_worker',
                'severity': 'Low',
                'message': 'Solo worker detected - safety concern if working at height'
            })
        
        # Check for equipment without supervision
        equipment = [d for d in detections if d['class_name'] == 'equipment']
        if equipment and len(persons) == 0:
            anomalies.append({
                'type': 'unsupervised_equipment',
                'severity': 'Medium',
                'message': 'Equipment detected without worker supervision'
            })
        
        return anomalies
    
    def get_behavior_summary(self, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of all behaviors detected
        
        Args:
            detections: List of detections
            
        Returns:
            Behavior summary
        """
        safety_alerts = []
        
        safety_alerts.extend(self.detect_unsafe_proximity(detections))
        safety_alerts.extend(self.detect_congestion(detections))
        safety_alerts.extend(self.detect_anomalies(detections))
        
        return {
            'total_alerts': len(safety_alerts),
            'critical_count': sum(1 for a in safety_alerts if a['severity'] == 'Critical'),
            'high_count': sum(1 for a in safety_alerts if a['severity'] == 'High'),
            'medium_count': sum(1 for a in safety_alerts if a['severity'] == 'Medium'),
            'low_count': sum(1 for a in safety_alerts if a['severity'] == 'Low'),
            'alerts': safety_alerts
        }
