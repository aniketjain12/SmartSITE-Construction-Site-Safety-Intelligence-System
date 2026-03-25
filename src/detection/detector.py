"""
Core Object Detector - Main detection engine using YOLOv8
"""

import numpy as np
import cv2
from typing import List, Dict, Tuple, Any
import sys
from pathlib import Path

# Add src directory to path for absolute imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models.model_loader import ModelLoader
from utils.logger import Logger
from utils.config_manager import ConfigManager


logger = Logger.get_logger(__name__)


class ObjectDetector:
    """Main object detection engine using YOLOv8"""
    
    def __init__(self, model_name: str = "yolov8m", confidence_threshold: float = 0.45):
        """
        Initialize detector
        
        Args:
            model_name: YOLO model name
            confidence_threshold: Minimum confidence for detections
        """
        self.model = ModelLoader.load_model(model_name)
        self.confidence_threshold = confidence_threshold
        self.class_names = self.model.names  # Get class names from model
        logger.info(f"ObjectDetector initialized with {model_name}")
    
    def detect(self, frame: np.ndarray, conf: float = None) -> List[Dict[str, Any]]:
        """
        Detect objects in frame
        
        Args:
            frame: Input frame
            conf: Override confidence threshold
            
        Returns:
            List of detection dictionaries
        """
        if conf is None:
            conf = self.confidence_threshold
        
        try:
            # Run inference
            results = self.model(frame, conf=conf, verbose=False)
            detections = []
            
            if results and len(results) > 0:
                result = results[0]
                boxes = result.boxes
                
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = box.conf[0].cpu().numpy()
                    class_id = int(box.cls[0].cpu().numpy())
                    class_name = self.class_names[class_id]
                    
                    detection = {
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'confidence': float(confidence),
                        'class_id': class_id,
                        'class_name': class_name,
                        'center': ((x1 + x2) / 2, (y1 + y2) / 2)
                    }
                    detections.append(detection)
            
            return detections
        
        except Exception as e:
            logger.error(f"Detection error: {str(e)}")
            return []
    
    def detect_batch(self, frames: List[np.ndarray], conf: float = None) -> List[List[Dict[str, Any]]]:
        """
        Detect objects in batch of frames
        
        Args:
            frames: List of input frames
            conf: Override confidence threshold
            
        Returns:
            List of detection lists
        """
        try:
            batch_results = self.model(frames, conf=conf or self.confidence_threshold, verbose=False)
            all_detections = []
            
            for result in batch_results:
                frame_detections = []
                boxes = result.boxes
                
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = box.conf[0].cpu().numpy()
                    class_id = int(box.cls[0].cpu().numpy())
                    class_name = self.class_names[class_id]
                    
                    detection = {
                        'bbox': [float(x1), float(y1), float(x2), float(y2)],
                        'confidence': float(confidence),
                        'class_id': class_id,
                        'class_name': class_name,
                        'center': ((x1 + x2) / 2, (y1 + y2) / 2)
                    }
                    frame_detections.append(detection)
                
                all_detections.append(frame_detections)
            
            return all_detections
        
        except Exception as e:
            logger.error(f"Batch detection error: {str(e)}")
            return [[] for _ in frames]
    
    def filter_by_class(self, detections: List[Dict[str, Any]], 
                       class_names: List[str]) -> List[Dict[str, Any]]:
        """
        Filter detections by class name
        
        Args:
            detections: List of detections
            class_names: List of class names to filter
            
        Returns:
            Filtered detections
        """
        return [d for d in detections if d['class_name'] in class_names]
    
    def get_detection_statistics(self, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get statistics about detections
        
        Args:
            detections: List of detections
            
        Returns:
            Statistics dictionary
        """
        class_counts = {}
        confidences = []
        
        for detection in detections:
            class_name = detection['class_name']
            class_counts[class_name] = class_counts.get(class_name, 0) + 1
            confidences.append(detection['confidence'])
        
        return {
            'total_detections': len(detections),
            'class_counts': class_counts,
            'avg_confidence': np.mean(confidences) if confidences else 0,
            'max_confidence': max(confidences) if confidences else 0,
            'min_confidence': min(confidences) if confidences else 0
        }
