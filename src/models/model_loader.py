"""
Model Loader - Load and manage YOLOv8 model
"""

import torch
from pathlib import Path
from ultralytics import YOLO
import sys

# Add src directory to path for absolute imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import Logger
from utils.config_manager import ConfigManager


logger = Logger.get_logger(__name__)


class ModelLoader:
    """Load and cache YOLO models"""
    
    _models = {}
    
    @staticmethod
    def load_model(model_name: str = "yolov8m", use_gpu: bool = True) -> YOLO:
        """
        Load YOLO model
        
        Args:
            model_name: Model name (e.g., 'yolov8m')
            use_gpu: Whether to use GPU
            
        Returns:
            YOLO model instance
        """
        if model_name in ModelLoader._models:
            logger.info(f"Using cached model: {model_name}")
            return ModelLoader._models[model_name]
        
        try:
            logger.info(f"Loading model: {model_name}")
            
            # Check if GPU is available
            device = "0" if use_gpu and torch.cuda.is_available() else "cpu"
            if device == "0":
                logger.info(f"GPU detected. Using CUDA device: {torch.cuda.get_device_name(0)}")
            else:
                logger.info("Using CPU for inference")
            
            # Load model
            model = YOLO(f"{model_name}.pt")
            model.to(device)
            
            # Store in cache
            ModelLoader._models[model_name] = model
            
            logger.info(f"Model {model_name} loaded successfully")
            return model
        
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {str(e)}")
            raise
    
    @staticmethod
    def get_model_info(model: YOLO) -> dict:
        """Get model information"""
        return {
            "model_name": model.model_name if hasattr(model, 'model_name') else "Unknown",
            "task": model.task if hasattr(model, 'task') else "detect",
            "device": str(model.device) if hasattr(model, 'device') else "cpu"
        }
