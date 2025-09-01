"""
Configuration Manager for Human-Signal AI
Handles system configuration and settings
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import json
import logging

logger = logging.getLogger(__name__)

class Config:
    """Configuration manager for Human-Signal AI"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "config.json"
        self.config = self._load_default_config()
        self._load_config_file()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration values"""
        return {
            "system": {
                "name": "Human-Signal AI",
                "version": "1.0.0",
                "debug": False,
                "log_level": "INFO"
            },
            "server": {
                "host": "0.0.0.0",
                "port": 8000,
                "workers": 1
            },
            "camera": {
                "device_id": 0,
                "frame_width": 640,
                "frame_height": 480,
                "fps": 30,
                "enable_recording": False,
                "recording_path": "recordings/"
            },
            "vision": {
                "face_detection": {
                    "enabled": True,
                    "confidence_threshold": 0.5,
                    "max_faces": 1
                },
                "pose_detection": {
                    "enabled": True,
                    "confidence_threshold": 0.5
                },
                "landmark_tracking": {
                    "enabled": True,
                    "smoothing_factor": 0.8
                }
            },
            "cognitive": {
                "analysis_interval": 1.0,  # seconds
                "baseline_calibration_time": 60,  # seconds
                "attention": {
                    "blink_threshold": 0.2,
                    "gaze_stability_threshold": 0.7,
                    "head_movement_threshold": 0.3
                },
                "fatigue": {
                    "eye_closure_threshold": 0.6,
                    "yawn_threshold": 0.5,
                    "head_droop_threshold": 0.4
                },
                "stress": {
                    "facial_tension_threshold": 0.6,
                    "rapid_movement_threshold": 0.5,
                    "posture_rigidity_threshold": 0.6
                }
            },
            "alerts": {
                "enabled": True,
                "notification_sound": True,
                "popup_alerts": True,
                "email_alerts": False,
                "thresholds": {
                    "attention": {"low": 0.3, "medium": 0.2, "high": 0.1},
                    "fatigue": {"low": 0.6, "medium": 0.7, "high": 0.8},
                    "stress": {"low": 0.6, "medium": 0.7, "high": 0.8}
                }
            },
            "ui": {
                "theme": "modern",
                "refresh_rate": 10,  # Hz
                "chart_history_length": 100,
                "enable_animations": True
            },
            "storage": {
                "data_retention_days": 30,
                "enable_logging": True,
                "log_file": "logs/human_signal_ai.log",
                "data_directory": "data/"
            }
        }
    
    def _load_config_file(self):
        """Load configuration from file if it exists"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    file_config = json.load(f)
                    self._merge_config(file_config)
                    logger.info(f"Configuration loaded from {self.config_file}")
            else:
                self._save_config_file()
                logger.info(f"Default configuration saved to {self.config_file}")
        except Exception as e:
            logger.warning(f"Failed to load configuration file: {e}, using defaults")
    
    def _merge_config(self, file_config: Dict[str, Any]):
        """Merge file configuration with defaults"""
        def merge_dicts(default: Dict[str, Any], override: Dict[str, Any]):
            for key, value in override.items():
                if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                    merge_dicts(default[key], value)
                else:
                    default[key] = value
        
        merge_dicts(self.config, file_config)
    
    def _save_config_file(self):
        """Save current configuration to file"""
        try:
            # Create directory if it doesn't exist
            config_path = Path(self.config_file)
            config_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            
            logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            logger.error(f"Failed to save configuration file: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot notation key"""
        try:
            keys = key.split('.')
            value = self.config
            
            for k in keys:
                value = value[k]
            
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any):
        """Set configuration value by dot notation key"""
        try:
            keys = key.split('.')
            config = self.config
            
            # Navigate to the parent of the target key
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            # Set the value
            config[keys[-1]] = value
            
            # Save to file
            self._save_config_file()
            
            logger.info(f"Configuration updated: {key} = {value}")
        except Exception as e:
            logger.error(f"Failed to set configuration {key}: {e}")
    
    def get_camera_config(self) -> Dict[str, Any]:
        """Get camera configuration"""
        return self.config.get("camera", {})
    
    def get_vision_config(self) -> Dict[str, Any]:
        """Get vision processing configuration"""
        return self.config.get("vision", {})
    
    def get_cognitive_config(self) -> Dict[str, Any]:
        """Get cognitive analysis configuration"""
        return self.config.get("cognitive", {})
    
    def get_alert_config(self) -> Dict[str, Any]:
        """Get alert system configuration"""
        return self.config.get("alerts", {})
    
    def get_ui_config(self) -> Dict[str, Any]:
        """Get UI configuration"""
        return self.config.get("ui", {})
    
    def get_storage_config(self) -> Dict[str, Any]:
        """Get storage configuration"""
        return self.config.get("storage", {})
    
    def is_debug_mode(self) -> bool:
        """Check if debug mode is enabled"""
        return self.config.get("system", {}).get("debug", False)
    
    def get_log_level(self) -> str:
        """Get logging level"""
        return self.config.get("system", {}).get("log_level", "INFO")
    
    def get_server_config(self) -> Dict[str, Any]:
        """Get server configuration"""
        return self.config.get("server", {})
    
    def reload(self):
        """Reload configuration from file"""
        self._load_config_file()
        logger.info("Configuration reloaded")
    
    def reset_to_defaults(self):
        """Reset configuration to default values"""
        self.config = self._load_default_config()
        self._save_config_file()
        logger.info("Configuration reset to defaults")
    
    def export_config(self, filepath: str):
        """Export current configuration to a file"""
        try:
            with open(filepath, 'w') as f:
                json.dump(self.config, f, indent=2)
            logger.info(f"Configuration exported to {filepath}")
        except Exception as e:
            logger.error(f"Failed to export configuration: {e}")
    
    def import_config(self, filepath: str):
        """Import configuration from a file"""
        try:
            with open(filepath, 'r') as f:
                imported_config = json.load(f)
            
            self._merge_config(imported_config)
            self._save_config_file()
            logger.info(f"Configuration imported from {filepath}")
        except Exception as e:
            logger.error(f"Failed to import configuration: {e}")
    
    def validate_config(self) -> bool:
        """Validate current configuration"""
        try:
            # Basic validation checks
            required_keys = [
                "system.name",
                "system.version",
                "server.host",
                "server.port",
                "camera.device_id",
                "camera.frame_width",
                "camera.frame_height"
            ]
            
            for key in required_keys:
                if self.get(key) is None:
                    logger.error(f"Missing required configuration: {key}")
                    return False
            
            # Validate ranges
            if not (1 <= self.get("server.port", 0) <= 65535):
                logger.error("Invalid server port")
                return False
            
            if not (1 <= self.get("camera.frame_width", 0) <= 4096):
                logger.error("Invalid frame width")
                return False
            
            if not (1 <= self.get("camera.frame_height", 0) <= 4096):
                logger.error("Invalid frame height")
                return False
            
            logger.info("Configuration validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            return False
    
    def get_config_summary(self) -> Dict[str, Any]:
        """Get a summary of current configuration"""
        return {
            "system": {
                "name": self.get("system.name"),
                "version": self.get("system.version"),
                "debug": self.is_debug_mode(),
                "log_level": self.get_log_level()
            },
            "server": {
                "host": self.get("server.host"),
                "port": self.get("server.port")
            },
            "camera": {
                "device_id": self.get("camera.device_id"),
                "resolution": f"{self.get('camera.frame_width')}x{self.get('camera.frame_height')}",
                "fps": self.get("camera.fps")
            },
            "features": {
                "face_detection": self.get("vision.face_detection.enabled"),
                "pose_detection": self.get("vision.pose_detection.enabled"),
                "alerts": self.get("alerts.enabled"),
                "recording": self.get("camera.enable_recording")
            }
        }
