"""
Camera Manager for Human-Signal AI
Handles webcam input, face detection, and posture analysis
"""

import asyncio
import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Tuple, Dict, Any
import logging
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class FaceLandmarks:
    """Face landmark data structure"""
    left_eye: np.ndarray
    right_eye: np.ndarray
    nose: np.ndarray
    mouth: np.ndarray
    head_pose: Tuple[float, float, float]  # pitch, yaw, roll
    eye_aspect_ratio: float
    mouth_aspect_ratio: float

@dataclass
class PostureData:
    """Posture analysis data structure"""
    shoulder_angle: float
    neck_angle: float
    back_straightness: float
    head_position: Tuple[float, float, float]

class CameraManager:
    """Manages camera input and computer vision processing"""
    
    def __init__(self):
        self.camera = None
        self.is_running = False
        self.current_frame = None
        self.face_mesh = None
        self.pose_detector = None
        
        # MediaPipe setup
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Analysis results
        self.face_landmarks: Optional[FaceLandmarks] = None
        self.posture_data: Optional[PostureData] = None
        
        # Face detection state
        self.face_detected = False
        self.face_detection_confidence = 0.0
        
        # Cognitive state data for overlay
        self.cognitive_states = {
            "attention": 0.0,
            "fatigue": 0.0,
            "stress": 0.0,
            "happiness": 0.0,
            "sadness": 0.0,
            "confidence": 0.0,
            "face_detected": False
        }
        
        # Configuration
        self.frame_width = 640
        self.frame_height = 480
        self.fps = 30
        
        # Overlay settings
        self.show_overlay = True
        self.overlay_alpha = 0.8
        
        # Callback for cognitive state analyzer
        self.cognitive_analyzer_callback = None
        
    def set_cognitive_analyzer_callback(self, callback):
        """Set callback to update cognitive state analyzer"""
        self.cognitive_analyzer_callback = callback
    
    def update_cognitive_states(self, states: Dict[str, Any]):
        """Update cognitive states for overlay display"""
        self.cognitive_states.update(states)
    
    def toggle_overlay(self):
        """Toggle the cognitive state overlay on/off"""
        self.show_overlay = not self.show_overlay
        logger.info(f"Cognitive state overlay: {'ON' if self.show_overlay else 'OFF'}")
    
    def set_overlay_alpha(self, alpha: float):
        """Set overlay transparency (0.0 = transparent, 1.0 = opaque)"""
        self.overlay_alpha = max(0.0, min(1.0, alpha))
        
    async def initialize(self):
        """Initialize camera and detection models"""
        try:
            # Initialize camera
            self.camera = cv2.VideoCapture(0)
            if not self.camera.isOpened():
                raise RuntimeError("Failed to open camera")
            
            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.frame_width)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.frame_height)
            self.camera.set(cv2.CAP_PROP_FPS, self.fps)
            
            # Initialize MediaPipe models
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            self.pose_detector = self.mp_pose.Pose(
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            logger.info("Camera manager initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize camera manager: {e}")
            raise
    
    async def start(self):
        """Start camera processing loop"""
        if self.is_running:
            logger.warning("Camera manager already running")
            return
        
        self.is_running = True
        asyncio.create_task(self._processing_loop())
        logger.info("Camera processing started")
    
    async def stop(self):
        """Stop camera processing"""
        self.is_running = False
        logger.info("Camera processing stopped")
    
    async def _processing_loop(self):
        """Main processing loop for camera frames"""
        while self.is_running:
            try:
                # Capture frame
                ret, frame = self.camera.read()
                if not ret:
                    logger.warning("Failed to capture frame")
                    continue
                
                # Process frame
                self.current_frame = frame
                await self._analyze_frame(frame)
                
                # Add cognitive state overlay
                if self.show_overlay:
                    frame_with_overlay = self._add_cognitive_overlay(frame.copy())
                    self.current_frame = frame_with_overlay
                
                # Update cognitive state analyzer with current data
                if self.cognitive_analyzer_callback:
                    self.cognitive_analyzer_callback(
                        face_landmarks=self.face_landmarks,
                        posture_data=self.posture_data,
                        face_detected=self.face_detected
                    )
                
                # Control frame rate
                await asyncio.sleep(1.0 / self.fps)
                
            except Exception as e:
                logger.error(f"Error in processing loop: {e}")
                await asyncio.sleep(0.1)
    
    def _add_cognitive_overlay(self, frame: np.ndarray) -> np.ndarray:
        """Add cognitive state overlay to the camera frame"""
        try:
            # Create overlay canvas
            overlay = frame.copy()
            
            # Get frame dimensions
            height, width = frame.shape[:2]
            
            # Define overlay colors
            colors = {
                "attention": (76, 175, 80),    # Green
                "fatigue": (33, 150, 243),     # Blue
                "stress": (244, 67, 54),       # Red
                "happiness": (255, 193, 7),    # Yellow
                "sadness": (156, 39, 176),     # Purple
                "confidence": (158, 158, 158)  # Gray
            }
            
            # Add header
            cv2.putText(overlay, "Human-Signal AI - Cognitive States", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(overlay, "Human-Signal AI - Cognitive States", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 1)
            
            # Add face detection status
            status_text = "Face Detected" if self.face_detected else "No Face Detected"
            status_color = (76, 175, 80) if self.face_detected else (244, 67, 54)
            cv2.putText(overlay, status_text, (width - 200, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)
            
            # Add cognitive state bars
            y_start = 70
            bar_width = 200
            bar_height = 20
            spacing = 35
            
            states = [
                ("Attention", "attention"),
                ("Fatigue", "fatigue"),
                ("Stress", "stress"),
                ("Happiness", "happiness"),
                ("Sadness", "sadness"),
                ("Confidence", "confidence")
            ]
            
            for i, (label, state_key) in enumerate(states):
                y_pos = y_start + i * spacing
                value = self.cognitive_states.get(state_key, 0.0)
                color = colors.get(state_key, (158, 158, 158))
                
                # Draw label
                cv2.putText(overlay, label, (10, y_pos + 15), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                cv2.putText(overlay, label, (10, y_pos + 15), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
                
                # Draw background bar
                cv2.rectangle(overlay, (120, y_pos), (120 + bar_width, y_pos + bar_height), 
                             (100, 100, 100), -1)
                
                # Draw filled bar
                fill_width = int(bar_width * value)
                if fill_width > 0:
                    cv2.rectangle(overlay, (120, y_pos), (120 + fill_width, y_pos + bar_height), 
                                 color, -1)
                
                # Draw percentage text
                percentage = f"{int(value * 100)}%"
                cv2.putText(overlay, percentage, (120 + bar_width + 10, y_pos + 15), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                cv2.putText(overlay, percentage, (120 + bar_width + 10, y_pos + 15), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            
            # Add face mesh visualization if face is detected
            if self.face_detected and self.face_landmarks:
                self._draw_face_analysis(overlay)
            
            # Blend overlay with original frame
            blended = cv2.addWeighted(frame, 1 - self.overlay_alpha, overlay, self.overlay_alpha, 0)
            
            return blended
            
        except Exception as e:
            logger.error(f"Error adding cognitive overlay: {e}")
            return frame
    
    def _draw_face_analysis(self, frame: np.ndarray):
        """Draw face analysis indicators on the frame"""
        try:
            if not self.face_landmarks:
                return
            
            # Get frame dimensions
            height, width = frame.shape[:2]
            
            # Draw eye aspect ratio indicator
            ear = self.face_landmarks.eye_aspect_ratio
            ear_text = f"EAR: {ear:.3f}"
            cv2.putText(frame, ear_text, (width - 200, height - 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.putText(frame, ear_text, (width - 200, height - 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            
            # Draw mouth aspect ratio indicator
            mar = self.face_landmarks.mouth_aspect_ratio
            mar_text = f"MAR: {mar:.3f}"
            cv2.putText(frame, mar_text, (width - 200, height - 80), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            cv2.putText(frame, mar_text, (width - 200, height - 80), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            
            # Draw head pose indicators
            pitch, yaw, roll = self.face_landmarks.head_pose
            pose_text = f"Pitch: {pitch:.1f}° Yaw: {yaw:.1f}° Roll: {roll:.1f}°"
            cv2.putText(frame, pose_text, (width - 200, height - 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 2)
            cv2.putText(frame, pose_text, (width - 200, height - 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
            
            # Draw face bounding box
            if hasattr(self.face_landmarks, 'nose'):
                nose_x, nose_y = int(self.face_landmarks.nose[0]), int(self.face_landmarks.nose[1])
                box_size = 100
                cv2.rectangle(frame, (nose_x - box_size//2, nose_y - box_size//2), 
                             (nose_x + box_size//2, nose_y + box_size//2), 
                             (0, 255, 0), 2)
            
        except Exception as e:
            logger.error(f"Error drawing face analysis: {e}")
    
    async def _analyze_frame(self, frame: np.ndarray):
        """Analyze frame for face and posture data"""
        try:
            # Convert to RGB for MediaPipe
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Face analysis
            face_results = self.face_mesh.process(rgb_frame)
            if face_results.multi_face_landmarks:
                self.face_landmarks = self._extract_face_landmarks(
                    face_results.multi_face_landmarks[0],
                    frame.shape
                )
                self.face_detected = True
                self.face_detection_confidence = 0.9
                logger.debug("Face detected and analyzed")
            else:
                # No face detected
                self.face_landmarks = None
                self.face_detected = False
                self.face_detection_confidence = 0.0
                logger.debug("No face detected in frame")
            
            # Posture analysis
            pose_results = self.pose_detector.process(rgb_frame)
            if pose_results.pose_landmarks:
                self.posture_data = self._extract_posture_data(
                    pose_results.pose_landmarks,
                    frame.shape
                )
                
        except Exception as e:
            logger.error(f"Error analyzing frame: {e}")
            # Reset face detection on error
            self.face_detected = False
            self.face_detection_confidence = 0.0
    
    def _extract_face_landmarks(self, landmarks, frame_shape) -> FaceLandmarks:
        """Extract face landmarks and calculate metrics"""
        try:
            # Get key landmark points for eyes
            # Left eye landmarks (MediaPipe face mesh indices)
            left_eye_top = np.array([
                landmarks.landmark[386].x * frame_shape[1],
                landmarks.landmark[386].y * frame_shape[0]
            ])
            left_eye_bottom = np.array([
                landmarks.landmark[374].x * frame_shape[1],
                landmarks.landmark[374].y * frame_shape[0]
            ])
            left_eye_left = np.array([
                landmarks.landmark[263].x * frame_shape[1],
                landmarks.landmark[263].y * frame_shape[0]
            ])
            left_eye_right = np.array([
                landmarks.landmark[362].x * frame_shape[1],
                landmarks.landmark[362].y * frame_shape[0]
            ])
            
            # Right eye landmarks
            right_eye_top = np.array([
                landmarks.landmark[159].x * frame_shape[1],
                landmarks.landmark[159].y * frame_shape[0]
            ])
            right_eye_bottom = np.array([
                landmarks.landmark[145].x * frame_shape[1],
                landmarks.landmark[145].y * frame_shape[0]
            ])
            right_eye_left = np.array([
                landmarks.landmark[33].x * frame_shape[1],
                landmarks.landmark[33].y * frame_shape[0]
            ])
            right_eye_right = np.array([
                landmarks.landmark[133].x * frame_shape[1],
                landmarks.landmark[133].y * frame_shape[0]
            ])
            
            # Nose tip
            nose = np.array([
                landmarks.landmark[1].x * frame_shape[1],
                landmarks.landmark[1].y * frame_shape[0]
            ])
            
            # Mouth corners
            mouth_left = np.array([
                landmarks.landmark[61].x * frame_shape[1],
                landmarks.landmark[61].y * frame_shape[0]
            ])
            mouth_right = np.array([
                landmarks.landmark[291].x * frame_shape[1],
                landmarks.landmark[291].y * frame_shape[0]
            ])
            mouth_top = np.array([
                landmarks.landmark[13].x * frame_shape[1],
                landmarks.landmark[13].y * frame_shape[0]
            ])
            mouth_bottom = np.array([
                landmarks.landmark[14].x * frame_shape[1],
                landmarks.landmark[14].y * frame_shape[0]
            ])
            
            # Calculate eye aspect ratio (EAR) - average of both eyes
            left_ear = self._calculate_eye_aspect_ratio(
                left_eye_top, left_eye_bottom, left_eye_left, left_eye_right
            )
            right_ear = self._calculate_eye_aspect_ratio(
                right_eye_top, right_eye_bottom, right_eye_left, right_eye_right
            )
            avg_ear = (left_ear + right_ear) / 2.0
            
            # Calculate mouth aspect ratio (MAR)
            mar = self._calculate_mouth_aspect_ratio(
                mouth_top, mouth_bottom, mouth_left, mouth_right
            )
            
            # Calculate head pose (simplified)
            head_pose = self._calculate_head_pose(landmarks, frame_shape)
            
            return FaceLandmarks(
                left_eye=left_eye_top,  # Use top point as representative
                right_eye=right_eye_top,  # Use top point as representative
                nose=nose,
                mouth=mouth_top,  # Use top point as representative
                head_pose=head_pose,
                eye_aspect_ratio=avg_ear,
                mouth_aspect_ratio=mar
            )
            
        except Exception as e:
            logger.error(f"Error extracting face landmarks: {e}")
            return None
    
    def _extract_posture_data(self, landmarks, frame_shape) -> PostureData:
        """Extract posture data from pose landmarks"""
        try:
            # Get key pose points
            left_shoulder = np.array([
                landmarks.landmark[11].x * frame_shape[1],
                landmarks.landmark[11].y * frame_shape[0]
            ])
            right_shoulder = np.array([
                landmarks.landmark[12].x * frame_shape[1],
                landmarks.landmark[12].y * frame_shape[0]
            ])
            left_ear = np.array([
                landmarks.landmark[7].x * frame_shape[1],
                landmarks.landmark[7].y * frame_shape[0]
            ])
            right_ear = np.array([
                landmarks.landmark[8].x * frame_shape[1],
                landmarks.landmark[8].y * frame_shape[0]
            ])
            left_hip = np.array([
                landmarks.landmark[23].x * frame_shape[1],
                landmarks.landmark[23].y * frame_shape[0]
            ])
            right_hip = np.array([
                landmarks.landmark[24].x * frame_shape[1],
                landmarks.landmark[24].y * frame_shape[0]
            ])
            
            # Calculate angles
            shoulder_angle = self._calculate_angle(left_shoulder, right_shoulder, left_hip)
            neck_angle = self._calculate_angle(left_ear, left_shoulder, left_hip)
            back_straightness = self._calculate_back_straightness(left_shoulder, right_shoulder, left_hip, right_hip)
            
            # Head position (average of both ears)
            head_position = (
                (left_ear[0] + right_ear[0]) / 2,
                (left_ear[1] + right_ear[1]) / 2,
                0  # Z coordinate not available from 2D pose
            )
            
            return PostureData(
                shoulder_angle=shoulder_angle,
                neck_angle=neck_angle,
                back_straightness=back_straightness,
                head_position=head_position
            )
            
        except Exception as e:
            logger.error(f"Error extracting posture data: {e}")
            return None
    
    def _calculate_eye_aspect_ratio(self, top, bottom, left, right) -> float:
        """Calculate eye aspect ratio (EAR)"""
        try:
            # Vertical distances
            v1 = np.linalg.norm(top - bottom)
            v2 = np.linalg.norm(top - bottom)
            
            # Horizontal distance
            h = np.linalg.norm(left - right)
            
            # EAR = (v1 + v2) / h
            if h > 0:
                ear = (v1 + v2) / (2.0 * h)
                return ear
            else:
                return 0.25  # Default EAR
                
        except Exception as e:
            logger.error(f"Error calculating EAR: {e}")
            return 0.25
    
    def _calculate_mouth_aspect_ratio(self, top, bottom, left, right) -> float:
        """Calculate mouth aspect ratio (MAR)"""
        try:
            # Vertical distance
            v = np.linalg.norm(top - bottom)
            
            # Horizontal distance
            h = np.linalg.norm(left - right)
            
            # MAR = v / h
            if h > 0:
                mar = v / h
                return mar
            else:
                return 0.15  # Default MAR
                
        except Exception as e:
            logger.error(f"Error calculating MAR: {e}")
            return 0.15
    
    def _calculate_head_pose(self, landmarks, frame_shape) -> Tuple[float, float, float]:
        """Calculate head pose angles (pitch, yaw, roll)"""
        try:
            # Use key facial landmarks to estimate head pose
            # This is a simplified calculation - in production you'd use more sophisticated methods
            
            # Get nose and eye landmarks
            nose = np.array([
                landmarks.landmark[1].x * frame_shape[1],
                landmarks.landmark[1].y * frame_shape[0]
            ])
            
            left_eye = np.array([
                landmarks.landmark[33].x * frame_shape[1],
                landmarks.landmark[33].y * frame_shape[0]
            ])
            
            right_eye = np.array([
                landmarks.landmark[263].x * frame_shape[1],
                landmarks.landmark[263].y * frame_shape[0]
            ])
            
            # Calculate pitch (head up/down) from nose position relative to eyes
            eye_center = (left_eye + right_eye) / 2
            pitch = np.arctan2(nose[1] - eye_center[1], abs(nose[0] - eye_center[0])) * 180 / np.pi
            
            # Calculate yaw (head left/right) from eye positions
            yaw = np.arctan2(right_eye[0] - left_eye[0], right_eye[1] - left_eye[1]) * 180 / np.pi
            
            # Calculate roll (head tilt) from eye positions
            roll = np.arctan2(right_eye[1] - left_eye[1], right_eye[0] - left_eye[0]) * 180 / np.pi
            
            return (pitch, yaw, roll)
            
        except Exception as e:
            logger.error(f"Error calculating head pose: {e}")
            return (0.0, 0.0, 0.0)
    
    def _calculate_angle(self, point1, point2, point3) -> float:
        """Calculate angle between three points"""
        try:
            v1 = point1 - point2
            v2 = point3 - point2
            
            cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
            cos_angle = np.clip(cos_angle, -1.0, 1.0)
            angle = np.arccos(cos_angle) * 180 / np.pi
            
            return angle
            
        except Exception as e:
            logger.error(f"Error calculating angle: {e}")
            return 90.0
    
    def _calculate_back_straightness(self, left_shoulder, right_shoulder, left_hip, right_hip) -> float:
        """Calculate back straightness score (0-1, higher is straighter)"""
        try:
            # Calculate shoulder and hip angles relative to horizontal
            shoulder_angle = abs(np.arctan2(right_shoulder[1] - left_shoulder[1], 
                                          right_shoulder[0] - left_shoulder[0]) * 180 / np.pi)
            hip_angle = abs(np.arctan2(right_hip[1] - left_hip[1], 
                                     right_hip[0] - left_hip[0]) * 180 / np.pi)
            
            # Perfect straightness would have 0 degree angles
            # Convert to 0-1 score (0 = very crooked, 1 = very straight)
            shoulder_straightness = max(0.0, 1.0 - (shoulder_angle / 45.0))
            hip_straightness = max(0.0, 1.0 - (hip_angle / 45.0))
            
            return (shoulder_straightness + hip_straightness) / 2.0
            
        except Exception as e:
            logger.error(f"Error calculating back straightness: {e}")
            return 0.8
    
    def get_frame_data(self) -> Optional[np.ndarray]:
        """Get current frame data"""
        return self.current_frame
    
    def get_current_analysis(self) -> Dict[str, Any]:
        """Get current analysis results"""
        return {
            "face_detected": self.face_detected,
            "face_detection_confidence": self.face_detection_confidence,
            "face_landmarks": self.face_landmarks,
            "posture_data": self.posture_data,
            "cognitive_states": self.cognitive_states,
            "timestamp": asyncio.get_event_loop().time()
        }
    
    def is_active(self) -> bool:
        """Check if camera manager is active"""
        return self.is_running and self.camera is not None and self.camera.isOpened()
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            self.is_running = False
            
            if self.camera:
                self.camera.release()
                self.camera = None
            
            if self.face_mesh:
                self.face_mesh.close()
                self.face_mesh = None
            
            if self.pose_detector:
                self.pose_detector.close()
                self.pose_detector = None
            
            logger.info("Camera manager cleanup complete")
            
        except Exception as e:
            logger.error(f"Error during camera manager cleanup: {e}")
