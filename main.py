#!/usr/bin/env python3
"""
Human-Signal AI: Main Application Entry Point
Real-time cognitive state monitoring through computer vision
"""

import asyncio
import logging
from pathlib import Path
from typing import Optional

import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from src.vision.camera_manager import CameraManager
from src.cognitive.state_analyzer import CognitiveStateAnalyzer
from src.ui.dashboard import DashboardManager
from src.utils.config import Config
from src.utils.logger import setup_logging

class HumanSignalAI:
    """Main Human-Signal AI application"""
    
    def __init__(self):
        # Setup logging
        setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Load configuration
        self.config = Config()
        
        # Initialize components
        self.camera_manager = CameraManager()
        self.cognitive_analyzer = CognitiveStateAnalyzer()
        self.dashboard_manager = DashboardManager()
        
        # Setup callback connection between camera and cognitive analyzer
        self.camera_manager.set_cognitive_analyzer_callback(
            self.cognitive_analyzer.update_vision_data
        )
        
        # Setup callback from cognitive analyzer to camera manager for overlay
        self.cognitive_analyzer.set_camera_callback(
            self.camera_manager.update_cognitive_states
        )
        
        # FastAPI app
        self.app = FastAPI(
            title="Human-Signal AI",
            description="Real-time cognitive state monitoring system",
            version="1.0.0"
        )
        
        # Mount static files
        self.app.mount("/static", StaticFiles(directory="static"), name="static")
        
        # Setup routes
        self._setup_routes()
        
        # WebSocket connections
        self.active_connections: list[WebSocket] = []
        
        self.logger.info("Human-Signal AI application initialized")
    
    def _setup_routes(self):
        """Setup API routes"""
        
        @self.app.get("/", response_class=HTMLResponse)
        async def get_dashboard():
            """Serve the main dashboard"""
            return self.dashboard_manager.dashboard_html
        
        @self.app.post("/start-monitoring")
        async def start_monitoring():
            """Start the monitoring system"""
            try:
                # Initialize components
                await self.camera_manager.initialize()
                await self.cognitive_analyzer.initialize()
                await self.dashboard_manager.initialize()
                
                # Start monitoring
                await self.camera_manager.start()
                await self.cognitive_analyzer.start()
                
                self.logger.info("Monitoring system started successfully")
                return {"status": "success", "message": "Monitoring started"}
                
            except Exception as e:
                self.logger.error(f"Failed to start monitoring: {e}")
                return {"status": "error", "message": str(e)}
        
        @self.app.post("/stop-monitoring")
        async def stop_monitoring():
            """Stop the monitoring system"""
            try:
                # Stop monitoring
                await self.camera_manager.stop()
                await self.cognitive_analyzer.stop()
                
                self.logger.info("Monitoring system stopped successfully")
                return {"status": "success", "message": "Monitoring stopped"}
                
            except Exception as e:
                self.logger.error(f"Failed to stop monitoring: {e}")
                return {"status": "error", "message": str(e)}
        
        @self.app.get("/health")
        async def health_check():
            """Health check endpoint"""
            return {
                "status": "healthy",
                "camera_active": self.camera_manager.is_active(),
                "cognitive_analyzer_ready": self.cognitive_analyzer.is_ready(),
                "dashboard_ready": self.dashboard_manager.is_initialized
            }
        
        @self.app.get("/cognitive-states")
        async def get_cognitive_states():
            """Get current cognitive states"""
            return self.cognitive_analyzer.get_current_states()
        
        @self.app.get("/alerts")
        async def get_alerts():
            """Get current alerts"""
            return self.cognitive_analyzer.get_alerts()
        
        @self.app.get("/state-history")
        async def get_state_history():
            """Get cognitive state history"""
            return self.cognitive_analyzer.get_state_history()
        
        # Camera overlay control endpoints
        @self.app.post("/camera/overlay/toggle")
        async def toggle_camera_overlay():
            """Toggle the cognitive state overlay on camera feed"""
            try:
                self.camera_manager.toggle_overlay()
                return {
                    "status": "success", 
                    "overlay_enabled": self.camera_manager.show_overlay
                }
            except Exception as e:
                self.logger.error(f"Failed to toggle overlay: {e}")
                return {"status": "error", "message": str(e)}
        
        @self.app.post("/camera/overlay/alpha")
        async def set_overlay_alpha(alpha: float):
            """Set overlay transparency (0.0 = transparent, 1.0 = opaque)"""
            try:
                self.camera_manager.set_overlay_alpha(alpha)
                return {
                    "status": "success", 
                    "alpha": self.camera_manager.overlay_alpha
                }
            except Exception as e:
                self.logger.error(f"Failed to set overlay alpha: {e}")
                return {"status": "error", "message": str(e)}
        
        @self.app.get("/camera/overlay/status")
        async def get_overlay_status():
            """Get current overlay status"""
            return {
                "overlay_enabled": self.camera_manager.show_overlay,
                "alpha": self.camera_manager.overlay_alpha
            }
        
        # WebSocket endpoints
        @self.app.websocket("/ws/camera")
        async def websocket_camera(websocket: WebSocket):
            """WebSocket endpoint for camera feed"""
            await websocket.accept()
            self.active_connections.append(websocket)
            
            try:
                while True:
                    # Send camera frame data
                    frame_data = self.camera_manager.get_frame_data()
                    if frame_data is not None:
                        # Encode frame as JPEG for transmission
                        import cv2
                        _, buffer = cv2.imencode('.jpg', frame_data, [cv2.IMWRITE_JPEG_QUALITY, 80])
                        await websocket.send_bytes(buffer.tobytes())
                    
                    await asyncio.sleep(1.0 / 30)  # 30 FPS
                    
            except Exception as e:
                self.logger.error(f"WebSocket camera error: {e}")
            finally:
                if websocket in self.active_connections:
                    self.active_connections.remove(websocket)
        
        @self.app.websocket("/ws/cognitive-states")
        async def websocket_cognitive_states(websocket: WebSocket):
            """WebSocket endpoint for cognitive state updates"""
            await websocket.accept()
            self.active_connections.append(websocket)
            
            try:
                while True:
                    # Send cognitive state data
                    states = self.cognitive_analyzer.get_current_states()
                    await websocket.send_json(states)
                    
                    await asyncio.sleep(1.0)  # 1 FPS updates
                    
            except Exception as e:
                self.logger.error(f"WebSocket cognitive states error: {e}")
            finally:
                if websocket in self.active_connections:
                    self.active_connections.remove(websocket)
        
        @self.app.websocket("/ws/alerts")
        async def websocket_alerts(websocket: WebSocket):
            """WebSocket endpoint for alert updates"""
            await websocket.accept()
            self.active_connections.append(websocket)
            
            try:
                while True:
                    # Send alert data
                    alerts = self.cognitive_analyzer.get_alerts()
                    await websocket.send_json(alerts)
                    
                    await asyncio.sleep(1.0)  # 1 FPS updates
                    
            except Exception as e:
                self.logger.error(f"WebSocket alerts error: {e}")
            finally:
                if websocket in self.active_connections:
                    self.active_connections.remove(websocket)
    
    async def startup(self):
        """Application startup event"""
        self.logger.info("Starting Human-Signal AI application...")
        
        try:
            # Initialize components
            await self.camera_manager.initialize()
            await self.cognitive_analyzer.initialize()
            await self.dashboard_manager.initialize()
            
            # Start monitoring automatically
            await self.camera_manager.start()
            await self.cognitive_analyzer.start()
            
            self.logger.info("Human-Signal AI application started successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to start application: {e}")
            raise
    
    async def shutdown(self):
        """Application shutdown event"""
        self.logger.info("Shutting down Human-Signal AI application...")
        
        try:
            # Stop monitoring
            await self.camera_manager.stop()
            await self.cognitive_analyzer.stop()
            
            # Cleanup components
            await self.camera_manager.cleanup()
            await self.cognitive_analyzer.cleanup()
            await self.dashboard_manager.cleanup()
            
            # Close WebSocket connections
            for websocket in self.active_connections:
                await websocket.close()
            
            self.logger.info("Human-Signal AI application shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Error during shutdown: {e}")

def main():
    app_instance = HumanSignalAI()
    app_instance.app.add_event_handler("startup", app_instance.startup)
    app_instance.app.add_event_handler("shutdown", app_instance.shutdown)
    
    uvicorn.run(
        app_instance.app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )

if __name__ == "__main__":
    main()
