"""
Video Processing Module - Handle video input/output and frame operations
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Generator, Tuple, Optional
import tempfile


class VideoProcessor:
    """Handle video reading, processing, and writing operations"""
    
    def __init__(self, input_path: str, output_fps: int = 15, target_size: Tuple[int, int] = (1280, 720)):
        """
        Initialize video processor
        
        Args:
            input_path: Path to input video file
            output_fps: Frames per second for output
            target_size: Target resolution (width, height)
        """
        self.input_path = Path(input_path)
        self.output_fps = output_fps
        self.target_size = target_size
        self.video_capture = None
        self.video_writer = None
        
        if not self.input_path.exists():
            raise FileNotFoundError(f"Video file not found: {input_path}")
        
        # Open video
        self.video_capture = cv2.VideoCapture(str(self.input_path))
        if not self.video_capture.isOpened():
            raise ValueError(f"Cannot open video file: {input_path}")
        
        # Get video properties
        self.fps = self.video_capture.get(cv2.CAP_PROP_FPS)
        self.total_frames = int(self.video_capture.get(cv2.CAP_PROP_FRAME_COUNT))
        self.width = int(self.video_capture.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.video_capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.frame_skip = max(1, int(self.fps / self.output_fps))
    
    def read_frames(self) -> Generator[Tuple[bool, np.ndarray], None, None]:
        """
        Read frames from video with proper skipping
        
        Yields:
            Tuple of (success, frame)
        """
        frame_count = 0
        
        while True:
            ret, frame = self.video_capture.read()
            
            if not ret:
                break
            
            # Skip frames if needed
            if frame_count % self.frame_skip == 0:
                # Resize frame
                resized_frame = cv2.resize(frame, self.target_size)
                yield True, resized_frame
            
            frame_count += 1
        
        yield False, None
    
    def write_frame(self, output_path: str, frame: np.ndarray) -> None:
        """
        Write frame to output video file
        
        Args:
            output_path: Path to output video file
            frame: Frame to write
        """
        if self.video_writer is None:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.video_writer = cv2.VideoWriter(
                output_path,
                fourcc,
                self.output_fps,
                self.target_size
            )
        
        self.video_writer.write(frame)
    
    def release(self):
        """Release video resources"""
        if self.video_capture:
            self.video_capture.release()
        if self.video_writer:
            self.video_writer.release()
        cv2.destroyAllWindows()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
    
    @property
    def video_info(self) -> dict:
        """Get video information"""
        return {
            "path": str(self.input_path),
            "fps": self.fps,
            "total_frames": self.total_frames,
            "width": self.width,
            "height": self.height,
            "duration_seconds": self.total_frames / self.fps if self.fps > 0 else 0
        }
