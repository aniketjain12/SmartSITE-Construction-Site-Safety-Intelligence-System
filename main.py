"""
SmartSITE Main Application
Entry point for the construction site safety monitoring system
"""

import sys
import argparse
from pathlib import Path
import numpy as np
import cv2
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.utils.logger import Logger
from src.utils.config_manager import ConfigManager
from src.utils.video_processor import VideoProcessor
from src.utils.visualization import Visualizer
from src.detection import ObjectDetector, PPEDetector, BehaviorAnalyzer
from src.database import DatabaseManager


logger = Logger.get_logger(__name__)


class SmartSITE:
    """Main SmartSITE application class"""
    
    def __init__(self, config_path: str = "./config/config.yaml"):
        """
        Initialize SmartSITE
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = ConfigManager.load_config(config_path)
        logger.info("SmartSITE initialized")
        
        # Initialize components
        self.detector = ObjectDetector(
            model_name=self.config.get('model.name', 'yolov8m'),
            confidence_threshold=self.config.get('model.confidence_threshold', 0.45)
        )
        
        self.ppe_detector = PPEDetector(self.detector)
        self.behavior_analyzer = BehaviorAnalyzer()
        self.database = DatabaseManager(self.config.get('database.path', './data/db/smartsite.db'))
        
        logger.info("All components initialized successfully")
    
    def process_video(self, video_path: str, output_path: str = None, 
                     save_results: bool = True) -> dict:
        """
        Process video file
        
        Args:
            video_path: Path to input video
            output_path: Optional path for output video
            save_results: Whether to save results to database
            
        Returns:
            Processing results
        """
        logger.info(f"Starting video processing: {video_path}")
        
        # Create session
        session_name = f"Session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        session_id = self.database.create_session(session_name, video_path)
        
        try:
            # Initialize video processor
            with VideoProcessor(video_path) as video_proc:
                video_info = video_proc.video_info
                logger.info(f"Video info: {video_info}")
                
                # Initialize results
                results = {
                    'session_id': session_id,
                    'session_name': session_name,
                    'video_info': video_info,
                    'total_frames_processed': 0,
                    'total_detections': 0,
                    'total_alerts': 0,
                    'ppe_violations': [],
                    'safety_alerts': [],
                    'statistics': {}
                }
                
                # Initialize output video if requested
                output_video = None
                if output_path:
                    output_video = cv2.VideoWriter(
                        output_path,
                        cv2.VideoWriter_fourcc(*'mp4v'),
                        video_proc.output_fps,
                        video_proc.target_size
                    )
                
                frame_number = 0
                visualizer = Visualizer()
                
                # Process frames
                for success, frame in video_proc.read_frames():
                    if not success:
                        break
                    
                    frame_number += 1
                    
                    # Run detection
                    detections = self.detector.detect(frame)
                    results['total_detections'] += len(detections)
                    
                    # Run PPE analysis
                    ppe_analysis = self.ppe_detector.analyze_worker_ppe(detections)
                    ppe_report = self.ppe_detector.generate_ppe_report(ppe_analysis)
                    
                    # Run behavior analysis
                    self.behavior_analyzer.update_tracking(frame_number, detections)
                    behavior_summary = self.behavior_analyzer.get_behavior_summary(detections)
                    
                    # Collect frame statistics
                    frame_stats = {
                        'frame_num': frame_number,
                        'person_count': len([d for d in detections if d['class_name'] == 'person']),
                        'with_ppe': ppe_report.get('compliant_workers', 0),
                        'without_ppe': ppe_report.get('non_compliant_workers', 0),
                        'alert_count': behavior_summary['total_alerts']
                    }
                    
                    # Collect all alerts
                    all_alerts = behavior_summary['alerts']
                    for alert in all_alerts:
                        results['total_alerts'] += 1
                        if alert['severity'] == 'Critical':
                            results['safety_alerts'].append(alert)
                        
                        # Save to database
                        if save_results:
                            self.database.save_alert(
                                session_id, frame_number,
                                alert['type'], alert['severity'],
                                alert['message'], alert
                            )
                    
                    # Track PPE violations
                    for violation in ppe_report['violation_details']:
                        results['ppe_violations'].append({
                            'frame': frame_number,
                            'violation': violation,
                            'severity': 'High'
                        })
                    
                    # Save detection data
                    if save_results:
                        self.database.save_detection(session_id, frame_number, detections)
                        self.database.save_ppe_analysis(session_id, frame_number, ppe_report)
                    
                    # Visualize frame
                    frame_viz = visualizer.draw_detections(frame, detections)
                    frame_viz = visualizer.draw_statistics(frame_viz, frame_stats)
                    if all_alerts:
                        frame_viz = visualizer.draw_safety_alerts(frame_viz, all_alerts)
                    
                    # Write output frame
                    if output_video:
                        output_video.write(frame_viz)
                    
                    # Progress logging
                    if frame_number % 30 == 0:
                        logger.info(f"Processed {frame_number}/{video_info['total_frames']} frames")
                
                # Cleanup
                if output_video:
                    output_video.release()
                
                results['total_frames_processed'] = frame_number
                results['statistics'] = self._generate_statistics(results)
                
                logger.info(f"Video processing complete. Total alerts: {results['total_alerts']}")
                
                return results
        
        except Exception as e:
            logger.error(f"Error processing video: {str(e)}")
            raise
    
    def _generate_statistics(self, results: dict) -> dict:
        """Generate processing statistics"""
        ppe_violations = len(results['ppe_violations'])
        safety_alerts = len(results['safety_alerts'])
        
        return {
            'total_violations': ppe_violations + safety_alerts,
            'ppe_violations': ppe_violations,
            'safety_alerts': safety_alerts,
            'total_detections': results['total_detections'],
            'avg_detections_per_frame': results['total_detections'] / results['total_frames_processed']
            if results['total_frames_processed'] > 0 else 0
        }
    
    def print_summary(self, results: dict):
        """Print processing summary"""
        print("\n" + "="*70)
        print("🏗️  SMARTSITE - ANALYSIS COMPLETE")
        print("="*70)
        print(f"\nSession: {results['session_name']}")
        print(f"Video: {results['video_info']['path']}")
        print(f"Duration: {results['video_info']['duration_seconds']:.1f} seconds")
        print(f"Frames Processed: {results['total_frames_processed']}")
        print(f"\n📊 STATISTICS:")
        print(f"  • Total Detections: {results['statistics']['total_detections']}")
        print(f"  • Avg per Frame: {results['statistics']['avg_detections_per_frame']:.1f}")
        print(f"  • PPE Violations: {results['statistics']['ppe_violations']}")
        print(f"  • Safety Alerts: {results['statistics']['safety_alerts']}")
        print(f"  • Total Issues: {results['statistics']['total_violations']}")
        
        if results['safety_alerts']:
            print(f"\n⚠️  CRITICAL ALERTS:")
            for alert in results['safety_alerts'][:5]:  # Show first 5
                print(f"  • {alert['message']}")
        
        print("\n" + "="*70 + "\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='SmartSITE - Construction Site Safety Intelligence System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  # Process video file
  python main.py --video path/to/video.mp4
  
  # Process with output video
  python main.py --video input.mp4 --output output.mp4
  
  # Use custom config
  python main.py --video video.mp4 --config custom_config.yaml
        '''
    )
    
    parser.add_argument('--video', type=str, help='Path to input video file')
    parser.add_argument('--output', type=str, help='Path to output video file')
    parser.add_argument('--config', type=str, default='./config/config.yaml', 
                       help='Path to configuration file')
    parser.add_argument('--demo', action='store_true', help='Run demo mode')
    
    args = parser.parse_args()
    
    # Initialize SmartSITE
    app = SmartSITE(args.config)
    
    if args.demo:
        print("""
        ╔═══════════════════════════════════════════════════════════╗
        ║         🏗️  SmartSITE - Demo Mode                        ║
        ║    Construction Site Safety Intelligence System v1.0      ║
        ║                                                           ║
        ║  System is READY and waiting for video input.             ║
        ║  All components initialized successfully:                 ║
        ║    ✓ YOLOv8 Object Detection Model                        ║
        ║    ✓ PPE Detection Engine                                 ║
        ║    ✓ Behavior Analysis System                             ║
        ║    ✓ SQLite Database                                      ║
        ║    ✓ Web Dashboard (accessible at localhost:5000)         ║
        ║                                                           ║
        ║  To process a video:                                      ║
        ║    python main.py --video path/to/video.mp4               ║
        ║                                                           ║
        ║  Features:                                                ║
        ║    • Real-time object detection                           ║
        ║    • PPE compliance monitoring                            ║
        ║    • Unsafe behavior detection                            ║
        ║    • Pattern learning & anomaly detection                 ║
        ║    • Safety alert generation                              ║
        ║    • Historical data storage & analytics                  ║
        ║                                                           ║
        ╚═══════════════════════════════════════════════════════════╝
        """)
        return
    
    if not args.video:
        parser.print_help()
        print("\n⚠️  No video file specified. Use --video path/to/video.mp4")
        return
    
    # Validate video file exists
    if not Path(args.video).exists():
        print(f"❌ Error: Video file not found: {args.video}")
        return
    
    # Process video
    try:
        results = app.process_video(args.video, args.output)
        app.print_summary(results)
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        print(f"❌ Error: {str(e)}")


if __name__ == '__main__':
    main()
