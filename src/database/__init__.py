"""
Database Manager - Store and retrieve analysis results
"""

import sqlite3
import json
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import sys

# Add src directory to path for absolute imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import Logger


logger = Logger.get_logger(__name__)


class NumpyEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle NumPy data types"""
    def default(self, obj):
        if isinstance(obj, np.float32):
            return float(obj)
        if isinstance(obj, np.float64):
            return float(obj)
        if isinstance(obj, np.int32):
            return int(obj)
        if isinstance(obj, np.int64):
            return int(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super().default(obj)


class DatabaseManager:
    """Manage SQLite database for storing analysis results"""
    
    def __init__(self, db_path: str = "./data/db/smartsite.db"):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = None
        self._init_database()
        logger.info(f"DatabaseManager initialized with {db_path}")
    
    def _init_database(self) -> None:
        """Initialize database tables"""
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # Create tables
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS analysis_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_name TEXT NOT NULL,
                    video_path TEXT,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    total_frames INTEGER,
                    duration_seconds FLOAT,
                    status TEXT DEFAULT 'in_progress'
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    frame_number INTEGER,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    detections JSON,
                    FOREIGN KEY (session_id) REFERENCES analysis_sessions(id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS safety_alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    frame_number INTEGER,
                    alert_type TEXT,
                    severity TEXT,
                    message TEXT,
                    details JSON,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES analysis_sessions(id)
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS ppe_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    frame_number INTEGER,
                    total_workers INTEGER,
                    compliant_workers INTEGER,
                    compliance_rate FLOAT,
                    violation_details JSON,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES analysis_sessions(id)
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Database initialized successfully")
        
        except Exception as e:
            logger.error(f"Database initialization error: {str(e)}")
            raise
    
    def create_session(self, session_name: str, video_path: str = None) -> int:
        """
        Create analysis session
        
        Args:
            session_name: Name of session
            video_path: Path to video file
            
        Returns:
            Session ID
        """
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                '''INSERT INTO analysis_sessions (session_name, video_path) 
                   VALUES (?, ?)''',
                (session_name, video_path)
            )
            
            conn.commit()
            session_id = cursor.lastrowid
            conn.close()
            
            logger.info(f"Session created: {session_name} (ID: {session_id})")
            return session_id
        
        except Exception as e:
            logger.error(f"Failed to create session: {str(e)}")
            raise
    
    def save_detection(self, session_id: int, frame_number: int, 
                      detections: List[Dict[str, Any]]) -> None:
        """
        Save frame detections
        
        Args:
            session_id: Session ID
            frame_number: Frame number
            detections: Detection data
        """
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                '''INSERT INTO detections (session_id, frame_number, detections)
                   VALUES (?, ?, ?)''',
                (session_id, frame_number, json.dumps(detections, cls=NumpyEncoder))
            )
            
            conn.commit()
            conn.close()
        
        except Exception as e:
            logger.error(f"Failed to save detection: {str(e)}")
    
    def save_alert(self, session_id: int, frame_number: int, 
                  alert_type: str, severity: str, message: str, 
                  details: Dict[str, Any] = None) -> None:
        """
        Save safety alert
        
        Args:
            session_id: Session ID
            frame_number: Frame number
            alert_type: Type of alert
            severity: Severity level
            message: Alert message
            details: Additional details
        """
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                '''INSERT INTO safety_alerts 
                   (session_id, frame_number, alert_type, severity, message, details)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (session_id, frame_number, alert_type, severity, message, 
                 json.dumps(details or {}, cls=NumpyEncoder))
            )
            
            conn.commit()
            conn.close()
        
        except Exception as e:
            logger.error(f"Failed to save alert: {str(e)}")
    
    def save_ppe_analysis(self, session_id: int, frame_number: int, 
                         analysis: Dict[str, Any]) -> None:
        """
        Save PPE analysis
        
        Args:
            session_id: Session ID
            frame_number: Frame number
            analysis: PPE analysis results
        """
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute(
                '''INSERT INTO ppe_analysis 
                   (session_id, frame_number, total_workers, compliant_workers, 
                    compliance_rate, violation_details)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (session_id, frame_number, 
                 analysis.get('total_workers', 0),
                 analysis.get('compliant_workers', 0),
                 analysis.get('compliance_rate', 0),
                 json.dumps(analysis.get('violation_details', []), cls=NumpyEncoder))
            )
            
            conn.commit()
            conn.close()
        
        except Exception as e:
            logger.error(f"Failed to save PPE analysis: {str(e)}")
    
    def get_session_summary(self, session_id: int) -> Dict[str, Any]:
        """
        Get session summary
        
        Args:
            session_id: Session ID
            
        Returns:
            Session summary
        """
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # Get session info
            cursor.execute('SELECT * FROM analysis_sessions WHERE id = ?', (session_id,))
            session = cursor.fetchone()
            
            if not session:
                return {}
            
            # Get alert counts
            cursor.execute(
                'SELECT severity, COUNT(*) FROM safety_alerts WHERE session_id = ? GROUP BY severity',
                (session_id,)
            )
            severity_counts = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Get PPE statistics
            cursor.execute(
                'SELECT AVG(compliance_rate) FROM ppe_analysis WHERE session_id = ?',
                (session_id,)
            )
            avg_compliance = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'session_id': session[0],
                'session_name': session[1],
                'video_path': session[2],
                'start_time': session[3],
                'end_time': session[4],
                'total_frames': session[5],
                'severity_counts': severity_counts,
                'avg_compliance_rate': avg_compliance
            }
        
        except Exception as e:
            logger.error(f"Failed to get session summary: {str(e)}")
            return {}
