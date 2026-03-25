"""
Logger Module - Centralized logging for SmartSITE
Handles file and console logging with rotation
"""

import logging
import logging.handlers
import os
from datetime import datetime
from pathlib import Path


class Logger:
    """Production-grade logger with file rotation and formatting"""
    
    _loggers = {}
    
    @staticmethod
    def get_logger(name: str, log_dir: str = "./logs", level: int = logging.INFO) -> logging.Logger:
        """
        Get or create a logger instance
        
        Args:
            name: Logger name (typically __name__)
            log_dir: Directory for log files
            level: Logging level
            
        Returns:
            Configured logger instance
        """
        if name in Logger._loggers:
            return Logger._loggers[name]
        
        # Create log directory if it doesn't exist
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # Prevent duplicate handlers
        if logger.hasHandlers():
            return logger
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        
        # File handler with rotation
        log_file = os.path.join(log_dir, f"{name}.log")
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10485760,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        
        # Add handlers
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
        Logger._loggers[name] = logger
        return logger
