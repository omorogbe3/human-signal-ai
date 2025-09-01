"""
Dashboard Manager for Human-Signal AI
Provides web interface with real-time visualizations and alerts
"""

import asyncio
import logging
from typing import Dict, Any, Optional
from pathlib import Path
import time

logger = logging.getLogger(__name__)

class DashboardManager:
    """Manages the web-based dashboard for Human-Signal AI"""
    
    def __init__(self):
        self.is_initialized = False
        self.dashboard_html = self._load_dashboard_template()

    async def initialize(self):
        """Initialize dashboard components"""
        try:
            # Create static directory if it doesn't exist
            static_dir = Path("static")
            static_dir.mkdir(exist_ok=True)
            
            # Create CSS and JS files
            with open(static_dir / "style.css", "w") as f:
                f.write(self._get_css_content())
            
            with open(static_dir / "script.js", "w") as f:
                f.write(self._get_javascript_content())
            
            self.is_initialized = True
            logging.info("Static files created successfully")
            logging.info("Dashboard manager initialized successfully")
            
        except Exception as e:
            logging.error(f"Failed to initialize dashboard: {e}")
            raise

    def _load_dashboard_template(self) -> str:
        """Load the main dashboard HTML template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Human-Signal AI Dashboard</title>
    <link rel="stylesheet" href="/static/style.css">
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
</head>
<body>
    <div class="container">
        <header class="header">
            <h1>🧠 Human-Signal AI Dashboard</h1>
            <p>Real-time cognitive state monitoring through computer vision</p>
        </header>

        <div class="status-section">
            <div class="status-card">
                <h3>📹 Camera Status</h3>
                <div id="camera-status" class="status-indicator offline">Offline</div>
            </div>
            <div class="status-card">
                <h3>👤 Face Detection</h3>
                <div id="face-status" class="status-indicator offline">No Face Detected</div>
            </div>
            <div class="status-card">
                <h3>🧠 AI Analysis</h3>
                <div id="ai-status" class="status-indicator offline">Inactive</div>
            </div>
            <div class="status-card">
                <h3>🎯 Camera Overlay</h3>
                <div id="overlay-status" class="status-indicator offline">Inactive</div>
            </div>
        </div>

        <div class="main-content">
            <div class="left-panel">
                <div class="cognitive-states">
                    <h2>🧠 Cognitive States</h2>
                    
                    <div class="state-grid">
                        <div class="state-card attention">
                            <h3>🎯 Attention</h3>
                            <div class="state-value" id="attention-value">--</div>
                            <div class="state-bar">
                                <div class="state-fill" id="attention-fill"></div>
                            </div>
                        </div>
                        
                        <div class="state-card fatigue">
                            <h3>😴 Fatigue</h3>
                            <div class="state-value" id="fatigue-value">--</div>
                            <div class="state-bar">
                                <div class="state-fill" id="fatigue-fill"></div>
                            </div>
                        </div>
                        
                        <div class="state-card stress">
                            <h3>😰 Stress</h3>
                            <div class="state-value" id="stress-value">--</div>
                            <div class="state-bar">
                                <div class="state-fill" id="stress-fill"></div>
                            </div>
                        </div>
                        
                        <div class="state-card happiness">
                            <h3>😊 Happiness</h3>
                            <div class="state-value" id="happiness-value">--</div>
                            <div class="state-bar">
                                <div class="state-fill" id="happiness-fill"></div>
                            </div>
                        </div>
                        
                        <div class="state-card sadness">
                            <h3>😢 Sadness</h3>
                            <div class="state-value" id="sadness-value">--</div>
                            <div class="state-bar">
                                <div class="state-fill" id="sadness-fill"></div>
                            </div>
                        </div>
                        
                        <div class="state-card confidence">
                            <h3>🎯 Confidence</h3>
                            <div class="state-value" id="confidence-value">--</div>
                            <div class="state-bar">
                                <div class="state-fill" id="confidence-fill"></div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="alerts-section">
                    <h2>🚨 Alerts</h2>
                    <div id="alerts-container" class="alerts-container">
                        <div class="no-alerts">No active alerts</div>
                    </div>
                </div>
            </div>

            <div class="right-panel">
                <div class="camera-feed">
                    <h2>📹 Live Camera Feed</h2>
                    <div class="camera-container">
                        <img id="camera-image" src="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQwIiBoZWlnaHQ9IjQ4MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjMmYzNzQwIi8+PHRleHQgeD0iNTAlIiB5PSI1MCUiIGZvbnQtZmFtaWx5PSJBcmlhbCwgc2Fucy1zZXJpZiIgZm9udC1zaXplPSIxNCIgZmlsbD0iI2NjYyIgdGV4dC1hbmNob3I9Im1pZGRsZSI+Q2FtZXJhIGZlZWQgd2lsbCBhcHBlYXIgd2hlbiBtb25pdG9yaW5nIHN0YXJ0cw8vdGV4dD48L3N2Zz4=" alt="Camera Feed">
                        <div class="camera-overlay-controls">
                            <button id="fullscreen-btn" class="btn btn-primary btn-small">[ ] Full Screen</button>
                        </div>
                    </div>
                    
                    <div class="camera-controls">
                        <h3>🎯 Camera Overlay Controls</h3>
                        <div class="overlay-controls">
                            <button id="toggle-overlay-btn" class="btn btn-secondary">Toggle Overlay</button>
                            <div class="alpha-control">
                                <label for="overlay-alpha">Transparency:</label>
                                <input type="range" id="overlay-alpha" min="0" max="100" value="80" class="slider">
                                <span id="alpha-value">80%</span>
                            </div>
                        </div>
                        <div class="overlay-info">
                            <p><strong>Overlay Features:</strong></p>
                            <ul>
                                <li>🎯 Real-time cognitive state bars</li>
                                <li>👤 Face detection status</li>
                                <li>📊 Technical metrics (EAR, MAR, Head Pose)</li>
                                <li>🎨 Color-coded state indicators</li>
                            </ul>
                        </div>
                    </div>
                </div>

                <div class="charts-section">
                    <h2>📊 Real-time Charts</h2>
                    <div id="attention-chart" class="chart"></div>
                    <div id="fatigue-chart" class="chart"></div>
                    <div id="stress-chart" class="chart"></div>
                    <div id="happiness-chart" class="chart"></div>
                    <div id="sadness-chart" class="chart"></div>
                </div>
            </div>
        </div>

        <div class="controls">
            <button id="start-btn" class="btn btn-primary">🚀 Start Monitoring</button>
            <button id="stop-btn" class="btn btn-danger" disabled>⏹️ Stop Monitoring</button>
            <button id="reset-btn" class="btn btn-secondary">🔄 Reset</button>
        </div>
    </div>

    <script src="/static/script.js"></script>
</body>
</html>
        """

    def _get_css_content(self) -> str:
        """Get CSS content for the dashboard"""
        return """
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    color: #333;
}

.container {
    max-width: 1400px;
    margin: 0 auto;
    padding: 20px;
}

.header {
    text-align: center;
    margin-bottom: 30px;
    color: white;
}

.header h1 {
    font-size: 2.5rem;
    margin-bottom: 10px;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
}

.header p {
    font-size: 1.1rem;
    opacity: 0.9;
}

.status-section {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 20px;
    margin-bottom: 30px;
}

.status-card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    text-align: center;
}

.status-card h3 {
    margin-bottom: 15px;
    color: #555;
    font-size: 1rem;
}

.status-indicator {
    padding: 10px 20px;
    border-radius: 25px;
    font-weight: bold;
    font-size: 0.9rem;
}

.status-indicator.online {
    background: #d4edda;
    color: #155724;
    border: 2px solid #c3e6cb;
}

.status-indicator.offline {
    background: #f8d7da;
    color: #721c24;
    border: 2px solid #f5c6cb;
}

.main-content {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 30px;
    margin-bottom: 30px;
}

.left-panel, .right-panel {
    background: white;
    border-radius: 15px;
    padding: 25px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.1);
}

.cognitive-states h2, .alerts-section h2, .camera-feed h2, .charts-section h2 {
    margin-bottom: 20px;
    color: #333;
    font-size: 1.3rem;
}

.state-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 15px;
}

.state-card {
    padding: 20px;
    border-radius: 12px;
    text-align: center;
    border: 2px solid transparent;
    transition: all 0.3s ease;
}

.state-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(0,0,0,0.15);
}

.state-card.attention { background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%); }
.state-card.fatigue { background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); }
.state-card.stress { background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%); }
.state-card.happiness { background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%); }
.state-card.sadness { background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); }
.state-card.confidence { background: linear-gradient(135deg, #d299c2 0%, #fef9d7 100%); }

.state-card h3 {
    margin-bottom: 10px;
    color: #555;
    font-size: 1rem;
}

.state-value {
    font-size: 1.5rem;
    font-weight: bold;
    margin-bottom: 10px;
    color: #333;
}

.state-bar {
    width: 100%;
    height: 8px;
    background: rgba(255,255,255,0.5);
    border-radius: 4px;
    overflow: hidden;
}

.state-fill {
    height: 100%;
    background: linear-gradient(90deg, #4CAF50, #8BC34A);
    border-radius: 4px;
    transition: width 0.5s ease;
    width: 0%;
}

.alerts-container {
    min-height: 100px;
}

.alert {
    padding: 15px;
    margin-bottom: 10px;
    border-radius: 8px;
    border-left: 4px solid;
    background: #f8f9fa;
}

.alert.high {
    border-left-color: #dc3545;
    background: #f8d7da;
    color: #721c24;
}

.alert.medium {
    border-left-color: #ffc107;
    background: #fff3cd;
    color: #856404;
}

.alert.low {
    border-left-color: #28a745;
    background: #d4edda;
    color: #155724;
}

.no-alerts {
    text-align: center;
    color: #6c757d;
    font-style: italic;
    padding: 20px;
}

.camera-container {
    text-align: center;
    margin-bottom: 20px;
    position: relative;
    display: inline-block;
}

#camera-image {
    max-width: 100%;
    height: auto;
    border-radius: 10px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
    cursor: pointer;
}

.camera-container:fullscreen {
    background: #000;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0;
}

.camera-container:fullscreen #camera-image {
    border-radius: 0;
    box-shadow: none;
    max-width: 100vw;
    max-height: 100vh;
    width: auto;
    height: auto;
    object-fit: contain;
}

.camera-overlay-controls {
    position: absolute;
    top: 10px;
    right: 10px;
    z-index: 10;
}

.camera-overlay-controls .btn {
    background: rgba(0, 0, 0, 0.7);
    border: 2px solid rgba(255, 255, 255, 0.3);
    backdrop-filter: blur(10px);
    transition: all 0.3s ease;
}

.camera-overlay-controls .btn:hover {
    background: rgba(0, 0, 0, 0.9);
    border-color: rgba(255, 255, 255, 0.6);
    transform: scale(1.05);
}

.camera-controls {
    background: #f8f9fa;
    padding: 20px;
    border-radius: 10px;
    margin-top: 20px;
}

.camera-controls h3 {
    margin-bottom: 15px;
    color: #333;
    font-size: 1.1rem;
}

.overlay-controls {
    display: flex;
    align-items: center;
    gap: 20px;
    margin-bottom: 20px;
    flex-wrap: wrap;
}

.alpha-control {
    display: flex;
    align-items: center;
    gap: 10px;
}

.alpha-control label {
    font-weight: bold;
    color: #555;
}

.slider {
    width: 100px;
    height: 6px;
    border-radius: 3px;
    background: #ddd;
    outline: none;
    -webkit-appearance: none;
}

.slider::-webkit-slider-thumb {
    -webkit-appearance: none;
    appearance: none;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: #667eea;
    cursor: pointer;
}

.slider::-moz-range-thumb {
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: #667eea;
    cursor: pointer;
    border: none;
}

#alpha-value {
    font-weight: bold;
    color: #667eea;
    min-width: 40px;
}

.overlay-info {
    background: white;
    padding: 15px;
    border-radius: 8px;
    border-left: 4px solid #667eea;
}

.overlay-info p {
    margin-bottom: 10px;
    font-weight: bold;
    color: #333;
}

.overlay-info ul {
    list-style: none;
    padding-left: 0;
}

.overlay-info li {
    padding: 5px 0;
    color: #666;
}

.chart {
    height: 200px;
    margin-bottom: 20px;
    border-radius: 8px;
    background: #f8f9fa;
}

.controls {
    text-align: center;
}

.btn {
    padding: 12px 24px;
    margin: 0 10px;
    border: none;
    border-radius: 25px;
    font-size: 1rem;
    font-weight: bold;
    cursor: pointer;
    transition: all 0.3s ease;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 20px rgba(0,0,0,0.2);
}

.btn:disabled {
    opacity: 0.6;
    cursor: not-allowed;
    transform: none;
}

.btn-primary {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
}

.btn-danger {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
}

.btn-secondary {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
    color: white;
}

.btn-small {
    padding: 8px 16px;
    font-size: 0.8rem;
}

@media (max-width: 768px) {
    .main-content {
        grid-template-columns: 1fr;
    }
    
    .state-grid {
        grid-template-columns: 1fr;
    }
    
    .status-section {
        grid-template-columns: 1fr;
    }
    
    .overlay-controls {
        flex-direction: column;
        align-items: stretch;
    }
}
        """

    def _get_javascript_content(self) -> str:
        """Get JavaScript content for the dashboard"""
        return """
// Dashboard JavaScript functionality
class HumanSignalAIDashboard {
    constructor() {
        this.websockets = {};
        this.charts = {};
        this.isMonitoring = false;
        this.stateHistory = {
            attention: [],
            fatigue: [],
            stress: [],
            happiness: [],
            sadness: []
        };
        
        this.initialize();
    }

    initialize() {
        this.setupEventListeners();
        this.initializeCharts();
        this.updateStatus('offline');
        this.updateOverlayStatus('Inactive');
    }

    setupEventListeners() {
        document.getElementById('start-btn').addEventListener('click', () => this.startMonitoring());
        document.getElementById('stop-btn').addEventListener('click', () => this.stopMonitoring());
        document.getElementById('reset-btn').addEventListener('click', () => this.resetDashboard());
        
        // Camera overlay controls
        document.getElementById('toggle-overlay-btn').addEventListener('click', () => this.toggleOverlay());
        document.getElementById('overlay-alpha').addEventListener('input', (e) => this.updateOverlayAlpha(e.target.value));

        // Fullscreen button
        document.getElementById('fullscreen-btn').addEventListener('click', () => this.toggleFullscreen());
        
        // Listen for fullscreen changes (e.g., when user presses Escape)
        document.addEventListener('fullscreenchange', () => this.handleFullscreenChange());
    }

    async startMonitoring() {
        try {
            const response = await fetch('/start-monitoring', { method: 'POST' });
            const result = await response.json();
            
            if (result.status === 'success') {
                this.isMonitoring = true;
                this.updateButtonStates();
                this.connectWebSockets();
                this.updateStatus('online');
                this.showNotification('Monitoring started successfully!', 'success');
            } else {
                this.showNotification('Failed to start monitoring: ' + result.message, 'error');
            }
        } catch (error) {
            console.error('Error starting monitoring:', error);
            this.showNotification('Error starting monitoring', 'error');
        }
    }

    async stopMonitoring() {
        try {
            const response = await fetch('/stop-monitoring', { method: 'POST' });
            const result = await response.json();
            
            if (result.status === 'success') {
                this.isMonitoring = false;
                this.updateButtonStates();
                this.disconnectWebSockets();
                this.updateStatus('offline');
                this.showNotification('Monitoring stopped successfully!', 'success');
            } else {
                this.showNotification('Failed to stop monitoring: ' + result.message, 'error');
            }
        } catch (error) {
            console.error('Error stopping monitoring:', error);
            this.showNotification('Error stopping monitoring', 'error');
        }
    }

    resetDashboard() {
        this.stateHistory = {
            attention: [],
            fatigue: [],
            stress: [],
            happiness: [],
            sadness: []
        };
        
        this.updateCharts();
        this.clearAlerts();
        this.resetStateValues();
        this.showNotification('Dashboard reset successfully!', 'success');
    }

    updateButtonStates() {
        const startBtn = document.getElementById('start-btn');
        const stopBtn = document.getElementById('stop-btn');
        
        startBtn.disabled = this.isMonitoring;
        stopBtn.disabled = !this.isMonitoring;
    }

    async toggleOverlay() {
        try {
            const response = await fetch('/camera/overlay/toggle', { method: 'POST' });
            const result = await response.json();
            
            if (result.status === 'success') {
                const btn = document.getElementById('toggle-overlay-btn');
                if (result.overlay_enabled) {
                    btn.textContent = 'Hide Overlay';
                    btn.classList.add('btn-danger');
                    btn.classList.remove('btn-secondary');
                    this.updateOverlayStatus('Active');
                    this.showNotification('Camera overlay enabled!', 'success');
                } else {
                    btn.textContent = 'Show Overlay';
                    btn.classList.remove('btn-danger');
                    btn.classList.add('btn-secondary');
                    this.updateOverlayStatus('Inactive');
                    this.showNotification('Camera overlay disabled!', 'info');
                }
            } else {
                this.showNotification('Failed to toggle overlay: ' + result.message, 'error');
            }
        } catch (error) {
            console.error('Error toggling overlay:', error);
            this.showNotification('Error toggling overlay', 'error');
        }
    }

    async updateOverlayAlpha(value) {
        try {
            const alpha = parseFloat(value) / 100;
            const response = await fetch('/camera/overlay/alpha', { 
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ alpha: alpha })
            });
            
            const result = await response.json();
            if (result.status === 'success') {
                document.getElementById('alpha-value').textContent = value + '%';
            }
        } catch (error) {
            console.error('Error updating overlay alpha:', error);
        }
    }

    async toggleFullscreen() {
        const cameraFeed = document.querySelector('.camera-container');
        if (cameraFeed) {
            if (!document.fullscreenElement) {
                await cameraFeed.requestFullscreen();
                document.getElementById('fullscreen-btn').textContent = 'Exit Full Screen';
                document.getElementById('fullscreen-btn').classList.add('btn-danger');
                document.getElementById('fullscreen-btn').classList.remove('btn-primary');
            } else {
                await document.exitFullscreen();
                                 document.getElementById('fullscreen-btn').textContent = '[ ] Full Screen';
                document.getElementById('fullscreen-btn').classList.remove('btn-danger');
                document.getElementById('fullscreen-btn').classList.add('btn-primary');
            }
        }
    }

    handleFullscreenChange() {
        const cameraFeed = document.querySelector('.camera-container');
        const fullscreenBtn = document.getElementById('fullscreen-btn');

        if (cameraFeed && fullscreenBtn) {
            if (document.fullscreenElement) {
                fullscreenBtn.textContent = 'Exit Full Screen';
                fullscreenBtn.classList.add('btn-danger');
                fullscreenBtn.classList.remove('btn-primary');
            } else {
                                 fullscreenBtn.textContent = '[ ] Full Screen';
                fullscreenBtn.classList.remove('btn-danger');
                fullscreenBtn.classList.add('btn-primary');
            }
        }
    }

    connectWebSockets() {
        // Connect to cognitive states WebSocket
        this.websockets.cognitiveStates = new WebSocket(`ws://${window.location.host}/ws/cognitive-states`);
        this.websockets.cognitiveStates.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.updateCognitiveStates(data);
        };

        // Connect to camera WebSocket
        this.websockets.camera = new WebSocket(`ws://${window.location.host}/ws/camera`);
        this.websockets.camera.onmessage = (event) => {
            this.updateCameraFeed(event.data);
        };

        // Connect to alerts WebSocket
        this.websockets.alerts = new WebSocket(`ws://${window.location.host}/ws/alerts`);
        this.websockets.alerts.onmessage = (event) => {
            const data = JSON.parse(event.data);
            this.updateAlerts(data);
        };
    }

    disconnectWebSockets() {
        Object.values(this.websockets).forEach(ws => {
            if (ws && ws.readyState === WebSocket.OPEN) {
                ws.close();
            }
        });
        this.websockets = {};
    }

    updateCognitiveStates(data) {
        // Update face detection status
        const faceStatus = document.getElementById('face-status');
        if (data.face_detected) {
            faceStatus.textContent = 'Face Detected';
            faceStatus.className = 'status-indicator online';
        } else {
            faceStatus.textContent = 'No Face Detected';
            faceStatus.className = 'status-indicator offline';
        }

        // Update AI status
        const aiStatus = document.getElementById('ai-status');
        if (data.confidence > 0) {
            aiStatus.textContent = 'Active';
            aiStatus.className = 'status-indicator online';
        } else {
            aiStatus.textContent = 'Inactive';
            aiStatus.className = 'status-indicator offline';
        }

        // Update state values and bars
        this.updateStateValue('attention', data.attention);
        this.updateStateValue('fatigue', data.fatigue);
        this.updateStateValue('stress', data.stress);
        this.updateStateValue('happiness', data.happiness);
        this.updateStateValue('sadness', data.sadness);
        this.updateStateValue('confidence', data.confidence);

        // Update charts
        this.updateCharts(data);
    }

    updateStateValue(stateName, value) {
        const valueElement = document.getElementById(`${stateName}-value`);
        const fillElement = document.getElementById(`${stateName}-fill`);
        
        if (valueElement && fillElement) {
            const percentage = Math.round(value * 100);
            valueElement.textContent = `${percentage}%`;
            fillElement.style.width = `${percentage}%`;
            
            // Update color based on value
            if (percentage >= 70) {
                fillElement.style.background = 'linear-gradient(90deg, #4CAF50, #8BC34A)';
            } else if (percentage >= 40) {
                fillElement.style.background = 'linear-gradient(90deg, #FF9800, #FFC107)';
            } else {
                fillElement.style.background = 'linear-gradient(90deg, #F44336, #FF5722)';
            }
        }
    }

    updateCameraFeed(imageData) {
        const cameraImage = document.getElementById('camera-image');
        if (cameraImage) {
            const blob = new Blob([imageData], { type: 'image/jpeg' });
            const url = URL.createObjectURL(blob);
            cameraImage.src = url;
        }
    }

    updateAlerts(alerts) {
        const container = document.getElementById('alerts-container');
        
        if (alerts.length === 0) {
            container.innerHTML = '<div class="no-alerts">No active alerts</div>';
            return;
        }

        container.innerHTML = alerts.map(alert => `
            <div class="alert ${alert.severity}">
                <strong>${alert.type.toUpperCase()}</strong> - ${alert.message}
                <br><small>${new Date(alert.timestamp * 1000).toLocaleTimeString()}</small>
            </div>
        `).join('');
    }

    clearAlerts() {
        const container = document.getElementById('alerts-container');
        container.innerHTML = '<div class="no-alerts">No active alerts</div>';
    }

    resetStateValues() {
        ['attention', 'fatigue', 'stress', 'happiness', 'sadness', 'confidence'].forEach(state => {
            this.updateStateValue(state, 0);
        });
    }

    initializeCharts() {
        const chartConfig = {
            displayModeBar: false,
            responsive: true
        };

        const layout = {
            margin: { t: 10, r: 10, b: 30, l: 40 },
            xaxis: { showgrid: false, zeroline: false },
            yaxis: { showgrid: true, zeroline: false, range: [0, 1] },
            plot_bgcolor: 'rgba(0,0,0,0)',
            paper_bgcolor: 'rgba(0,0,0,0)',
            font: { size: 10 }
        };

        ['attention', 'fatigue', 'stress', 'happiness', 'sadness'].forEach(state => {
            this.charts[state] = Plotly.newPlot(`${state}-chart`, [{
                y: [],
                type: 'scatter',
                mode: 'lines',
                line: { color: this.getStateColor(state), width: 2 },
                fill: 'tonexty',
                fillcolor: this.getStateColor(state, 0.1)
            }], layout, chartConfig);
        });
    }

    getStateColor(state, alpha = 1) {
        const colors = {
            attention: `rgba(76, 175, 80, ${alpha})`,
            fatigue: `rgba(33, 150, 243, ${alpha})`,
            stress: `rgba(244, 67, 54, ${alpha})`,
            happiness: `rgba(255, 193, 7, ${alpha})`,
            sadness: `rgba(156, 39, 176, ${alpha})`
        };
        return colors[state] || `rgba(158, 158, 158, ${alpha})`;
    }

    updateCharts(data) {
        const timestamp = Date.now();
        
        ['attention', 'fatigue', 'stress', 'happiness', 'sadness'].forEach(state => {
            if (data[state] !== undefined) {
                this.stateHistory[state].push({
                    x: timestamp,
                    y: data[state]
                });

                // Keep only last 100 points
                if (this.stateHistory[state].length > 100) {
                    this.stateHistory[state] = this.stateHistory[state].slice(-100);
                }

                Plotly.update(`${state}-chart`, {
                    y: [this.stateHistory[state].map(point => point.y)]
                });
            }
        });
    }

    updateStatus(status) {
        const cameraStatus = document.getElementById('camera-status');
        if (status === 'online') {
            cameraStatus.textContent = 'Online';
            cameraStatus.className = 'status-indicator online';
        } else {
            cameraStatus.textContent = 'Offline';
            cameraStatus.className = 'status-indicator offline';
        }
    }

    updateOverlayStatus(status) {
        const overlayStatus = document.getElementById('overlay-status');
        if (status === 'Active') {
            overlayStatus.textContent = 'Active';
            overlayStatus.className = 'status-indicator online';
        } else {
            overlayStatus.textContent = 'Inactive';
            overlayStatus.className = 'status-indicator offline';
        }
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            color: white;
            font-weight: bold;
            z-index: 1000;
            animation: slideIn 0.3s ease;
        `;

        // Set background color based on type
        if (type === 'success') {
            notification.style.background = '#4CAF50';
        } else if (type === 'error') {
            notification.style.background = '#F44336';
        } else {
            notification.style.background = '#2196F3';
        }

        document.body.appendChild(notification);

        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new HumanSignalAIDashboard();
});
        """

    async def cleanup(self):
        """Cleanup dashboard resources"""
        try:
            self.is_initialized = False
            logging.info("Dashboard manager cleanup complete")
        except Exception as e:
            logging.error(f"Error during dashboard cleanup: {e}")
