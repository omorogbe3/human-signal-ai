"""
Cognitive State Analyzer for Human-Signal AI
Analyzes attention, fatigue, stress, happiness, and sadness from vision data
"""

import asyncio
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
import logging
from dataclasses import dataclass
from collections import deque
import time

logger = logging.getLogger(__name__)

@dataclass
class CognitiveState:
    """Cognitive state data structure"""
    attention: float  # 0-1, higher is more attentive
    fatigue: float    # 0-1, higher is more fatigued
    stress: float     # 0-1, higher is more stressed
    happiness: float  # 0-1, higher is happier
    sadness: float    # 0-1, higher is more sad
    confidence: float # 0-1, confidence in the assessment
    timestamp: float
    face_detected: bool  # Whether a face is currently detected

@dataclass
class Alert:
    """Alert data structure"""
    type: str  # "attention", "fatigue", "stress", "happiness", "sadness"
    severity: str  # "low", "medium", "high"
    message: str
    timestamp: float
    value: float

class CognitiveStateAnalyzer:
    """Analyzes cognitive states from vision data"""
    
    def __init__(self):
        self.is_running = False
        self.is_ready = False
        
        # State tracking
        self.current_state: Optional[CognitiveState] = None
        self.state_history: deque = deque(maxlen=300)  # 5 minutes at 1 FPS
        
        # Alert system
        self.alerts: List[Alert] = []
        self.alert_thresholds = {
            "attention": {"low": 0.3, "medium": 0.2, "high": 0.1},
            "fatigue": {"low": 0.6, "medium": 0.7, "high": 0.8},
            "stress": {"low": 0.6, "medium": 0.7, "high": 0.8},
            "happiness": {"low": 0.2, "medium": 0.1, "high": 0.05},
            "sadness": {"low": 0.6, "medium": 0.7, "high": 0.8}
        }
        
        # Analysis parameters
        self.attention_window = 30  # seconds
        self.fatigue_window = 60    # seconds
        self.stress_window = 45     # seconds
        self.emotion_window = 20    # seconds
        
        # Baseline calibration
        self.baseline_calibrated = False
        self.baseline_data = {
            "eye_aspect_ratios": deque(maxlen=100),
            "mouth_aspect_ratios": deque(maxlen=100),
            "head_movements": deque(maxlen=100),
            "posture_scores": deque(maxlen=100),
            "smile_scores": deque(maxlen=100),
            "frown_scores": deque(maxlen=100)
        }
        
        # State machine
        self.state_machine = {
            "attention": self._analyze_attention,
            "fatigue": self._analyze_fatigue,
            "stress": self._analyze_stress,
            "happiness": self._analyze_happiness,
            "sadness": self._analyze_sadness
        }
        
        # Vision data cache
        self.vision_data_cache = {
            "face_landmarks": None,
            "posture_data": None,
            "last_update": 0,
            "face_detected": False
        }
        
        # Camera callback for overlay updates
        self.camera_callback = None
    
    def set_camera_callback(self, callback):
        """Set callback to update camera overlay with cognitive states"""
        self.camera_callback = callback
    
    async def initialize(self):
        """Initialize the cognitive state analyzer"""
        try:
            # Initialize baseline calibration
            await self._calibrate_baseline()
            
            self.is_ready = True
            logger.info("Cognitive state analyzer initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize cognitive state analyzer: {e}")
            raise
    
    async def start(self):
        """Start the cognitive state analysis"""
        if self.is_running:
            logger.warning("Cognitive state analyzer already running")
            return
        
        self.is_running = True
        asyncio.create_task(self._analysis_loop())
        logger.info("Cognitive state analysis started")
    
    async def stop(self):
        """Stop the cognitive state analysis"""
        self.is_running = False
        logger.info("Cognitive state analysis stopped")
    
    def update_vision_data(self, face_landmarks=None, posture_data=None, face_detected=False):
        """Update vision data from camera manager"""
        self.vision_data_cache.update({
            "face_landmarks": face_landmarks,
            "posture_data": posture_data,
            "last_update": time.time(),
            "face_detected": face_detected
        })
    
    async def _analysis_loop(self):
        """Main analysis loop"""
        while self.is_running:
            try:
                # Update cognitive states based on current vision data
                await self._update_cognitive_states()
                
                # Check for alerts
                await self._check_alerts()
                
                # Control loop frequency
                await asyncio.sleep(1.0)  # 1 FPS analysis
                
            except Exception as e:
                logger.error(f"Error in analysis loop: {e}")
                await asyncio.sleep(1.0)
    
    async def _calibrate_baseline(self):
        """Calibrate baseline measurements for the user"""
        logger.info("Starting baseline calibration...")
        
        # In a real implementation, this would collect data over time
        # For now, we'll use reasonable defaults
        self.baseline_data["eye_aspect_ratios"].extend([0.25] * 50)
        self.baseline_data["mouth_aspect_ratios"].extend([0.15] * 50)
        self.baseline_data["head_movements"].extend([0.1] * 50)
        self.baseline_data["posture_scores"].extend([0.8] * 50)
        self.baseline_data["smile_scores"].extend([0.3] * 50)
        self.baseline_data["frown_scores"].extend([0.2] * 50)
        
        self.baseline_calibrated = True
        logger.info("Baseline calibration complete")
    
    async def _update_cognitive_states(self):
        """Update cognitive state assessments"""
        try:
            # Check if we have recent vision data
            if not self.vision_data_cache["face_detected"]:
                # No face detected - set default state
                new_state = CognitiveState(
                    attention=0.0,
                    fatigue=0.0,
                    stress=0.0,
                    happiness=0.0,
                    sadness=0.0,
                    confidence=0.0,
                    timestamp=time.time(),
                    face_detected=False
                )
                self.current_state = new_state
                self.state_history.append(new_state)
                
                # Update camera overlay
                if self.camera_callback:
                    self.camera_callback(self.get_current_states())
                
                return
            
            # Analyze each cognitive dimension
            attention_score = await self._analyze_attention()
            fatigue_score = await self._analyze_fatigue()
            stress_score = await self._analyze_stress()
            happiness_score = await self._analyze_happiness()
            sadness_score = await self._analyze_sadness()
            
            # Calculate confidence based on data quality
            confidence = self._calculate_confidence()
            
            # Create new cognitive state
            new_state = CognitiveState(
                attention=attention_score,
                fatigue=fatigue_score,
                stress=stress_score,
                happiness=happiness_score,
                sadness=sadness_score,
                confidence=confidence,
                timestamp=time.time(),
                face_detected=True
            )
            
            # Update current state and history
            self.current_state = new_state
            self.state_history.append(new_state)
            
            # Update camera overlay with real-time data
            if self.camera_callback:
                self.camera_callback(self.get_current_states())
            
            logger.debug(f"Updated cognitive state: A={attention_score:.2f}, F={fatigue_score:.2f}, S={stress_score:.2f}, H={happiness_score:.2f}, SD={sadness_score:.2f}")
            
        except Exception as e:
            logger.error(f"Error updating cognitive states: {e}")
    
    async def _analyze_attention(self) -> float:
        """Analyze attention level from vision data"""
        try:
            if not self.baseline_calibrated or not self.vision_data_cache["face_detected"]:
                return 0.0
            
            face_landmarks = self.vision_data_cache["face_landmarks"]
            if not face_landmarks:
                return 0.0
            
            # Calculate attention indicators from real vision data
            eye_blink_rate = self._calculate_blink_rate_from_landmarks(face_landmarks)
            gaze_stability = self._calculate_gaze_stability_from_landmarks(face_landmarks)
            head_movement = self._calculate_head_movement_from_landmarks(face_landmarks)
            
            # Weighted combination of indicators
            attention_score = (
                0.5 * eye_blink_rate +
                0.3 * gaze_stability +
                0.2 * (1.0 - head_movement)
            )
            
            # Normalize to 0-1 range
            attention_score = max(0.0, min(1.0, attention_score))
            
            return attention_score
            
        except Exception as e:
            logger.error(f"Error analyzing attention: {e}")
            return 0.0
    
    async def _analyze_fatigue(self) -> float:
        """Analyze fatigue level from vision data"""
        try:
            if not self.baseline_calibrated or not self.vision_data_cache["face_detected"]:
                return 0.0
            
            face_landmarks = self.vision_data_cache["face_landmarks"]
            if not face_landmarks:
                return 0.0
            
            # Calculate fatigue indicators from real vision data
            eye_closure = self._calculate_eye_closure_from_landmarks(face_landmarks)
            yawn_frequency = self._calculate_yawn_frequency_from_landmarks(face_landmarks)
            head_droop = self._calculate_head_droop_from_landmarks(face_landmarks)
            
            # Weighted combination of indicators
            fatigue_score = (
                0.5 * eye_closure +
                0.3 * yawn_frequency +
                0.2 * head_droop
            )
            
            # Normalize to 0-1 range
            fatigue_score = max(0.0, min(1.0, fatigue_score))
            
            return fatigue_score
            
        except Exception as e:
            logger.error(f"Error analyzing fatigue: {e}")
            return 0.0
    
    async def _analyze_stress(self) -> float:
        """Analyze stress level from vision data"""
        try:
            if not self.baseline_calibrated or not self.vision_data_cache["face_detected"]:
                return 0.0
            
            face_landmarks = self.vision_data_cache["face_landmarks"]
            if not face_landmarks:
                return 0.0
            
            # Calculate stress indicators from real vision data
            facial_tension = self._calculate_facial_tension_from_landmarks(face_landmarks)
            rapid_movements = self._calculate_rapid_movements_from_landmarks(face_landmarks)
            
            # Weighted combination of indicators
            stress_score = (
                0.6 * facial_tension +
                0.4 * rapid_movements
            )
            
            # Normalize to 0-1 range
            stress_score = max(0.0, min(1.0, stress_score))
            
            return stress_score
            
        except Exception as e:
            logger.error(f"Error analyzing stress: {e}")
            return 0.0
    
    async def _analyze_happiness(self) -> float:
        """Analyze happiness level from vision data"""
        try:
            if not self.baseline_calibrated or not self.vision_data_cache["face_detected"]:
                return 0.0
            
            face_landmarks = self.vision_data_cache["face_landmarks"]
            if not face_landmarks:
                return 0.0
            
            # Calculate happiness indicators from real vision data
            smile_intensity = self._calculate_smile_intensity_from_landmarks(face_landmarks)
            eye_brightness = self._calculate_eye_brightness_from_landmarks(face_landmarks)
            facial_relaxation = self._calculate_facial_relaxation_from_landmarks(face_landmarks)
            
            # Weighted combination of indicators
            happiness_score = (
                0.5 * smile_intensity +
                0.3 * eye_brightness +
                0.2 * facial_relaxation
            )
            
            # Normalize to 0-1 range
            happiness_score = max(0.0, min(1.0, happiness_score))
            
            return happiness_score
            
        except Exception as e:
            logger.error(f"Error analyzing happiness: {e}")
            return 0.0
    
    async def _analyze_sadness(self) -> float:
        """Analyze sadness level from vision data"""
        try:
            if not self.baseline_calibrated or not self.vision_data_cache["face_detected"]:
                return 0.0
            
            face_landmarks = self.vision_data_cache["face_landmarks"]
            if not face_landmarks:
                return 0.0
            
            # Calculate sadness indicators from real vision data
            frown_intensity = self._calculate_frown_intensity_from_landmarks(face_landmarks)
            eye_droop = self._calculate_eye_droop_from_landmarks(face_landmarks)
            mouth_downturn = self._calculate_mouth_downturn_from_landmarks(face_landmarks)
            
            # Weighted combination of indicators
            sadness_score = (
                0.4 * frown_intensity +
                0.3 * eye_droop +
                0.3 * mouth_downturn
            )
            
            # Normalize to 0-1 range
            sadness_score = max(0.0, min(1.0, sadness_score))
            
            return sadness_score
            
        except Exception as e:
            logger.error(f"Error analyzing sadness: {e}")
            return 0.0
    
    def _calculate_blink_rate_from_landmarks(self, face_landmarks) -> float:
        """Calculate blink rate from face landmarks"""
        try:
            # Use eye aspect ratio to detect blinks
            ear = face_landmarks.eye_aspect_ratio
            
            # Normalize EAR to 0-1 range (lower EAR = more closed eyes)
            # Typical EAR range: 0.15 (closed) to 0.35 (open)
            normalized_ear = max(0.0, min(1.0, (ear - 0.15) / (0.35 - 0.15)))
            
            return normalized_ear
            
        except Exception as e:
            logger.error(f"Error calculating blink rate: {e}")
            return 0.5
    
    def _calculate_gaze_stability_from_landmarks(self, face_landmarks) -> float:
        """Calculate gaze stability from face landmarks"""
        try:
            # Use head pose to determine gaze stability
            head_pose = face_landmarks.head_pose
            pitch, yaw, roll = head_pose
            
            # Calculate stability based on pose angles (lower = more stable)
            stability = 1.0 - (abs(pitch) + abs(yaw) + abs(roll)) / 180.0
            return max(0.0, min(1.0, stability))
            
        except Exception as e:
            logger.error(f"Error calculating gaze stability: {e}")
            return 0.5
    
    def _calculate_head_movement_from_landmarks(self, face_landmarks) -> float:
        """Calculate head movement from face landmarks"""
        try:
            # Use head pose to determine movement
            head_pose = face_landmarks.head_pose
            pitch, yaw, roll = head_pose
            
            # Calculate movement magnitude (higher = more movement)
            movement = (abs(pitch) + abs(yaw) + abs(roll)) / 180.0
            return min(1.0, movement)
            
        except Exception as e:
            logger.error(f"Error calculating head movement: {e}")
            return 0.3
    
    def _calculate_eye_closure_from_landmarks(self, face_landmarks) -> float:
        """Calculate eye closure from face landmarks"""
        try:
            # Use eye aspect ratio to determine eye closure
            ear = face_landmarks.eye_aspect_ratio
            
            # Normalize to closure (lower EAR = more closed)
            closure = 1.0 - max(0.0, min(1.0, (ear - 0.15) / (0.35 - 0.15)))
            return closure
            
        except Exception as e:
            logger.error(f"Error calculating eye closure: {e}")
            return 0.2
    
    def _calculate_yawn_frequency_from_landmarks(self, face_landmarks) -> float:
        """Calculate yawn frequency from face landmarks"""
        try:
            # Use mouth aspect ratio to detect yawning
            mar = face_landmarks.mouth_aspect_ratio
            
            # Normalize MAR to yawn detection (higher MAR = more open mouth)
            # Typical MAR range: 0.1 (closed) to 0.4 (open/yawning)
            yawn_score = max(0.0, min(1.0, (mar - 0.1) / (0.4 - 0.1)))
            return yawn_score
            
        except Exception as e:
            logger.error(f"Error calculating yawn frequency: {e}")
            return 0.1
    
    def _calculate_head_droop_from_landmarks(self, face_landmarks) -> float:
        """Calculate head droop from face landmarks"""
        try:
            # Use head pose pitch to detect head droop
            head_pose = face_landmarks.head_pose
            pitch = head_pose[0]  # Pitch angle
            
            # Positive pitch = head down, negative = head up
            # Normalize to droop score (higher = more drooped)
            droop_score = max(0.0, min(1.0, (pitch + 30) / 60))  # -30 to +30 degrees
            return droop_score
            
        except Exception as e:
            logger.error(f"Error calculating head droop: {e}")
            return 0.15
    
    def _calculate_facial_tension_from_landmarks(self, face_landmarks) -> float:
        """Calculate facial tension from face landmarks"""
        try:
            # Use mouth and eye measurements to detect tension
            ear = face_landmarks.eye_aspect_ratio
            mar = face_landmarks.mouth_aspect_ratio
            
            # Tension indicators: tight eyes and mouth
            eye_tension = 1.0 - max(0.0, min(1.0, (ear - 0.15) / (0.35 - 0.15)))
            mouth_tension = 1.0 - max(0.0, min(1.0, (mar - 0.1) / (0.4 - 0.1)))
            
            tension_score = (eye_tension + mouth_tension) / 2.0
            return tension_score
            
        except Exception as e:
            logger.error(f"Error calculating facial tension: {e}")
            return 0.15
    
    def _calculate_rapid_movements_from_landmarks(self, face_landmarks) -> float:
        """Calculate rapid movements from face landmarks"""
        try:
            # This would require temporal data to detect rapid changes
            # For now, use a placeholder based on current pose
            head_pose = face_landmarks.head_pose
            pitch, yaw, roll = head_pose
            
            # Simple movement magnitude
            movement = (abs(pitch) + abs(yaw) + abs(roll)) / 180.0
            return min(1.0, movement)
            
        except Exception as e:
            logger.error(f"Error calculating rapid movements: {e}")
            return 0.1
    
    def _calculate_smile_intensity_from_landmarks(self, face_landmarks) -> float:
        """Calculate smile intensity from face landmarks"""
        try:
            # Use mouth aspect ratio and shape to detect smiles
            mar = face_landmarks.mouth_aspect_ratio
            
            # Smiles typically have moderate MAR (not too open, not too closed)
            # Optimal smile MAR range: 0.2 to 0.3
            optimal_smile_mar = 0.25
            mar_diff = abs(mar - optimal_smile_mar)
            
            # Convert to smile score (lower difference = higher smile)
            smile_score = max(0.0, 1.0 - (mar_diff / 0.1))
            return smile_score
            
        except Exception as e:
            logger.error(f"Error calculating smile intensity: {e}")
            return 0.3
    
    def _calculate_eye_brightness_from_landmarks(self, face_landmarks) -> float:
        """Calculate eye brightness from face landmarks"""
        try:
            # Use eye aspect ratio as proxy for brightness
            # Brighter eyes are typically more open
            ear = face_landmarks.eye_aspect_ratio
            
            # Normalize to brightness (higher EAR = brighter eyes)
            brightness = max(0.0, min(1.0, (ear - 0.15) / (0.35 - 0.15)))
            return brightness
            
        except Exception as e:
            logger.error(f"Error calculating eye brightness: {e}")
            return 0.5
    
    def _calculate_facial_relaxation_from_landmarks(self, face_landmarks) -> float:
        """Calculate facial relaxation from face landmarks"""
        try:
            # Use eye and mouth measurements to detect relaxation
            ear = face_landmarks.eye_aspect_ratio
            mar = face_landmarks.mouth_aspect_ratio
            
            # Relaxation indicators: natural eye opening, relaxed mouth
            eye_relaxation = max(0.0, min(1.0, (ear - 0.15) / (0.35 - 0.15)))
            mouth_relaxation = max(0.0, min(1.0, (mar - 0.1) / (0.4 - 0.1)))
            
            relaxation_score = (eye_relaxation + mouth_relaxation) / 2.0
            return relaxation_score
            
        except Exception as e:
            logger.error(f"Error calculating facial relaxation: {e}")
            return 0.5
    
    def _calculate_frown_intensity_from_landmarks(self, face_landmarks) -> float:
        """Calculate frown intensity from face landmarks"""
        try:
            # Use mouth aspect ratio to detect frowns
            mar = face_landmarks.mouth_aspect_ratio
            
            # Frowns typically have lower MAR (tightened mouth)
            # Frown MAR range: 0.05 to 0.15
            optimal_frown_mar = 0.1
            mar_diff = abs(mar - optimal_frown_mar)
            
            # Convert to frown score (lower difference = higher frown)
            frown_score = max(0.0, 1.0 - (mar_diff / 0.05))
            return frown_score
            
        except Exception as e:
            logger.error(f"Error calculating frown intensity: {e}")
            return 0.2
    
    def _calculate_eye_droop_from_landmarks(self, face_landmarks) -> float:
        """Calculate eye droop from face landmarks"""
        try:
            # Use eye aspect ratio to detect drooping
            ear = face_landmarks.eye_aspect_ratio
            
            # Drooping eyes have lower EAR
            droop_score = 1.0 - max(0.0, min(1.0, (ear - 0.15) / (0.35 - 0.15)))
            return droop_score
            
        except Exception as e:
            logger.error(f"Error calculating eye droop: {e}")
            return 0.2
    
    def _calculate_mouth_downturn_from_landmarks(self, face_landmarks) -> float:
        """Calculate mouth downturn from face landmarks"""
        try:
            # This would require more detailed mouth landmark analysis
            # For now, use mouth aspect ratio as proxy
            mar = face_landmarks.mouth_aspect_ratio
            
            # Tightened mouth (lower MAR) can indicate downturn
            downturn_score = 1.0 - max(0.0, min(1.0, (mar - 0.1) / (0.4 - 0.1)))
            return downturn_score
            
        except Exception as e:
            logger.error(f"Error calculating mouth downturn: {e}")
            return 0.2
    
    def _calculate_confidence(self) -> float:
        """Calculate confidence in the cognitive state assessment"""
        try:
            # Factors affecting confidence:
            # 1. Face detection status
            # 2. Amount of data available
            # 3. Quality of vision data
            
            if not self.vision_data_cache["face_detected"]:
                return 0.0
            
            data_confidence = min(len(self.state_history) / 50.0, 1.0)
            
            # Base confidence when face is detected
            base_confidence = 0.7
            
            return max(0.0, min(1.0, base_confidence * data_confidence))
            
        except Exception as e:
            logger.error(f"Error calculating confidence: {e}")
            return 0.0
    
    async def _check_alerts(self):
        """Check for alert conditions and generate alerts"""
        if not self.current_state or not self.current_state.face_detected:
            return
        
        try:
            # Check each cognitive dimension
            for dimension in ["attention", "fatigue", "stress", "happiness", "sadness"]:
                value = getattr(self.current_state, dimension)
                thresholds = self.alert_thresholds[dimension]
                
                # Determine alert severity
                severity = None
                if value <= thresholds["high"]:
                    severity = "high"
                elif value <= thresholds["medium"]:
                    severity = "medium"
                elif value <= thresholds["low"]:
                    severity = "low"
                
                if severity:
                    # Check if we already have a recent alert for this dimension
                    if not self._has_recent_alert(dimension, severity):
                        alert = Alert(
                            type=dimension,
                            severity=severity,
                            message=self._generate_alert_message(dimension, severity, value),
                            timestamp=time.time(),
                            value=value
                        )
                        
                        self.alerts.append(alert)
                        logger.warning(f"Generated {severity} {dimension} alert: {alert.message}")
            
            # Clean up old alerts (keep last 10)
            if len(self.alerts) > 10:
                self.alerts = self.alerts[-10:]
                
        except Exception as e:
            logger.error(f"Error checking alerts: {e}")
    
    def _has_recent_alert(self, alert_type: str, severity: str) -> bool:
        """Check if we have a recent alert of the same type and severity"""
        current_time = time.time()
        recent_threshold = 30  # seconds
        
        for alert in reversed(self.alerts):
            if (alert.type == alert_type and 
                alert.severity == severity and 
                current_time - alert.timestamp < recent_threshold):
                return True
        
        return False
    
    def _generate_alert_message(self, alert_type: str, severity: str, value: float) -> str:
        """Generate human-readable alert message"""
        messages = {
            "attention": {
                "low": f"Attention level is very low ({value:.1%}). Consider taking a break.",
                "medium": f"Attention level is below normal ({value:.1%}). Try to refocus.",
                "high": f"Attention level is low ({value:.1%}). You may be distracted."
            },
            "fatigue": {
                "low": f"Fatigue level is elevated ({value:.1%}). Consider resting soon.",
                "medium": f"Fatigue level is high ({value:.1%}). Take a break now.",
                "high": f"Fatigue level is very high ({value:.1%}). Stop and rest immediately."
            },
            "stress": {
                "low": f"Stress level is elevated ({value:.1%}). Try to relax.",
                "medium": f"Stress level is high ({value:.1%}). Consider stress management.",
                "high": f"Stress level is very high ({value:.1%}). Seek support if needed."
            },
            "happiness": {
                "low": f"Happiness level is very low ({value:.1%}). Consider activities that bring joy.",
                "medium": f"Happiness level is below normal ({value:.1%}). Try to engage in positive activities.",
                "high": f"Happiness level is low ({value:.1%}). You may need emotional support."
            },
            "sadness": {
                "low": f"Sadness level is elevated ({value:.1%}). Consider talking to someone.",
                "medium": f"Sadness level is high ({value:.1%}). Seek emotional support.",
                "high": f"Sadness level is very high ({value:.1%}). Please reach out for help immediately."
            }
        }
        
        return messages.get(alert_type, {}).get(severity, "Alert condition detected.")
    
    def get_current_states(self) -> Dict[str, Any]:
        """Get current cognitive states for WebSocket transmission"""
        if not self.current_state:
            return {
                "attention": 0.0,
                "fatigue": 0.0,
                "stress": 0.0,
                "happiness": 0.0,
                "sadness": 0.0,
                "confidence": 0.0,
                "timestamp": time.time(),
                "face_detected": False
            }
        
        return {
            "attention": self.current_state.attention,
            "fatigue": self.current_state.fatigue,
            "stress": self.current_state.stress,
            "happiness": self.current_state.happiness,
            "sadness": self.current_state.sadness,
            "confidence": self.current_state.confidence,
            "timestamp": self.current_state.timestamp,
            "face_detected": self.current_state.face_detected
        }
    
    def get_alerts(self) -> List[Dict[str, Any]]:
        """Get current alerts"""
        return [
            {
                "type": alert.type,
                "severity": alert.severity,
                "message": alert.message,
                "timestamp": alert.timestamp,
                "value": alert.value
            }
            for alert in self.alerts
        ]
    
    def get_state_history(self) -> List[Dict[str, Any]]:
        """Get cognitive state history"""
        return [
            {
                "attention": state.attention,
                "fatigue": state.fatigue,
                "stress": state.stress,
                "happiness": state.happiness,
                "sadness": state.sadness,
                "confidence": state.confidence,
                "timestamp": state.timestamp,
                "face_detected": state.face_detected
            }
            for state in self.state_history
        ]
    
    def is_ready(self) -> bool:
        """Check if analyzer is ready"""
        return self.is_ready
    
    async def cleanup(self):
        """Cleanup resources"""
        try:
            self.is_running = False
            self.is_ready = False
            
            # Clear data
            self.state_history.clear()
            self.alerts.clear()
            
            logger.info("Cognitive state analyzer cleanup complete")
            
        except Exception as e:
            logger.error(f"Error during cognitive state analyzer cleanup: {e}")
