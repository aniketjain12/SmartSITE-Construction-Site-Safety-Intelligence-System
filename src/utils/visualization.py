"""
Visualization Module - Render detections and analysis on frames
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Any
import colorsys


class Visualizer:
    """Handle visualization of detections and analysis results"""
    
    # Color mapping for different classes
    CLASS_COLORS = {
        'person': (0, 255, 0),          # Green
        'hardhat': (0, 165, 255),       # Orange
        'vest': (255, 0, 0),            # Blue
        'equipment': (255, 255, 0),     # Cyan
        'vehicle': (0, 0, 255),         # Red
        'safety_cone': (255, 0, 255),   # Magenta
        'emergency_light': (0, 255, 255),  # Yellow
        'rope': (128, 0, 128),          # Purple
        'ladder': (165, 42, 42)         # Brown
    }
    
    SAFETY_STATUS_COLORS = {
        'safe': (0, 255, 0),            # Green
        'warning': (0, 165, 255),       # Orange
        'danger': (0, 0, 255)           # Red
    }
    
    @staticmethod
    def draw_detections(frame: np.ndarray, detections: List[Dict[str, Any]], 
                       confidence_threshold: float = 0.45) -> np.ndarray:
        """
        Draw bounding boxes and labels for detections
        
        Args:
            frame: Input frame
            detections: List of detection dictionaries
            confidence_threshold: Minimum confidence to draw
            
        Returns:
            Frame with drawn detections
        """
        frame_copy = frame.copy()
        
        for detection in detections:
            if detection['confidence'] < confidence_threshold:
                continue
            
            # Extract detection info
            x1, y1, x2, y2 = map(int, detection['bbox'])
            class_name = detection['class_name']
            confidence = detection['confidence']
            
            # Get color
            color = Visualizer.CLASS_COLORS.get(class_name, (255, 255, 255))
            
            # Draw bounding box
            cv2.rectangle(frame_copy, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
            
            # Background rectangle for label
            cv2.rectangle(frame_copy, (x1, y1 - 25), (x1 + label_size[0], y1), color, -1)
            cv2.putText(frame_copy, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame_copy
    
    @staticmethod
    def draw_safety_alerts(frame: np.ndarray, alerts: List[Dict[str, Any]]) -> np.ndarray:
        """
        Draw safety alerts on frame
        
        Args:
            frame: Input frame
            alerts: List of alert dictionaries
            
        Returns:
            Frame with alert overlays
        """
        frame_copy = frame.copy()
        h, w = frame.shape[:2]
        
        # Draw alert panel
        if alerts:
            alert_y = 30
            for idx, alert in enumerate(alerts[:5]):  # Max 5 alerts displayed
                severity = alert.get('severity', 'medium')
                color = Visualizer.SAFETY_STATUS_COLORS.get(
                    'danger' if severity in ['critical', 'high'] else 'warning'
                )
                
                alert_text = f"⚠ {alert['type']}: {alert['message']}"
                
                # Draw alert background
                cv2.rectangle(frame_copy, (10, alert_y - 20), (w - 10, alert_y + 10), color, -1)
                cv2.putText(frame_copy, alert_text, (20, alert_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
                
                alert_y += 35
        
        return frame_copy
    
    @staticmethod
    def draw_statistics(frame: np.ndarray, stats: Dict[str, Any]) -> np.ndarray:
        """
        Draw statistics on frame
        
        Args:
            frame: Input frame
            stats: Dictionary of statistics
            
        Returns:
            Frame with statistics overlay
        """
        frame_copy = frame.copy()
        h, w = frame.shape[:2]
        
        # Draw semi-transparent background for stats
        overlay = frame_copy.copy()
        cv2.rectangle(overlay, (w - 350, 10), (w - 10, 150), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.3, frame_copy, 0.7, 0, frame_copy)
        
        # Draw text
        y_offset = 35
        stats_text = [
            f"Frame: {stats.get('frame_num', 0)}",
            f"People: {stats.get('person_count', 0)}",
            f"With PPE: {stats.get('with_ppe', 0)}",
            f"Without PPE: {stats.get('without_ppe', 0)}",
            f"Alerts: {stats.get('alert_count', 0)}"
        ]
        
        for text in stats_text:
            cv2.putText(frame_copy, text, (w - 340, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            y_offset += 25
        
        return frame_copy
    
    @staticmethod
    def draw_trajectory(frame: np.ndarray, trajectories: Dict[int, List[Tuple[int, int]]],
                       color: Tuple[int, int, int] = (0, 255, 0)) -> np.ndarray:
        """
        Draw object trajectories
        
        Args:
            frame: Input frame
            trajectories: Dictionary mapping object ID to list of points
            color: RGB color for trajectories
            
        Returns:
            Frame with trajectories drawn
        """
        frame_copy = frame.copy()
        
        for obj_id, points in trajectories.items():
            if len(points) > 1:
                # Draw polyline
                points_array = np.array(points, dtype=np.int32)
                cv2.polylines(frame_copy, [points_array], False, color, 2)
                
                # Draw endpoint
                cv2.circle(frame_copy, tuple(points[-1]), 5, color, -1)
        
        return frame_copy
