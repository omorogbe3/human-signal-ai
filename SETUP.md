# 🚀 Human-Signal AI Setup Guide

This guide will walk you through setting up and running your Human-Signal AI system for real-time cognitive state monitoring.

## 📋 Prerequisites

### System Requirements
- **OS**: Windows 10/11, macOS 10.15+, or Ubuntu 18.04+
- **Python**: Python 3.8 or higher
- **RAM**: Minimum 4GB, recommended 8GB+
- **Storage**: At least 2GB free space
- **Camera**: Webcam or USB camera
- **GPU**: Optional but recommended for better performance

### Python Version Check
```bash
python --version
# Should show Python 3.8 or higher
```

## 🛠️ Installation Steps

### 1. Clone or Download the Project
```bash
# If using git
git clone <repository-url>
cd human-signal-ai

# Or simply extract the downloaded files to a folder
```

### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
# Install all required packages
pip install -r requirements.txt

# If you encounter issues with specific packages, try:
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

### 4. Verify Installation
```bash
# Test the system components
python test_system.py
```

## 🔧 Configuration

### Initial Setup
The system will automatically create a `config.json` file with default settings. You can customize:

- **Camera settings**: Device ID, resolution, FPS
- **Analysis parameters**: Thresholds for attention, fatigue, stress
- **Alert settings**: Notification preferences and thresholds
- **Server settings**: Host, port, and other network options

### Configuration File Location
- **Default**: `config.json` in the project root
- **Custom**: Specify path when initializing Config class

### Key Configuration Options
```json
{
  "camera": {
    "device_id": 0,           // Camera device number
    "frame_width": 640,       // Video width
    "frame_height": 480,      // Video height
    "fps": 30                 // Frames per second
  },
  "cognitive": {
    "analysis_interval": 1.0, // Analysis frequency in seconds
    "baseline_calibration_time": 60 // Calibration time in seconds
  }
}
```

## 🚀 Running the System

### Quick Start
```bash
# Simple way to run
python run.py
```

### Manual Start
```bash
# Run the main application
python main.py
```

### Access the Dashboard
1. Open your web browser
2. Navigate to: `http://localhost:8000`
3. Click "Start Monitoring" to begin

## 📱 Using the Dashboard

### Main Features
- **Live Camera Feed**: Real-time video with face and posture detection
- **Cognitive States**: Live attention, fatigue, and stress monitoring
- **Real-time Charts**: Dynamic graphs showing trends over time
- **Smart Alerts**: Pop-up notifications for concerning states

### Control Panel
- **Start Monitoring**: Begin cognitive state analysis
- **Stop Monitoring**: Pause the system
- **Status Indicators**: Show system health and camera status

### Understanding the Data
- **Attention**: 0-100% (higher is more attentive)
- **Fatigue**: 0-100% (higher is more fatigued)
- **Stress**: 0-100% (higher is more stressed)

## 🔍 Troubleshooting

### Common Issues

#### 1. Camera Not Working
```bash
# Check camera permissions
# Windows: Allow camera access in Privacy Settings
# macOS: Allow camera access in System Preferences
# Linux: Check video device permissions

# Test camera with OpenCV
python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera available:', cap.isOpened())"
```

#### 2. Import Errors
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python path
python -c "import sys; print(sys.path)"
```

#### 3. Port Already in Use
```bash
# Change port in config.json
"server": {
  "port": 8001  // Use different port
}

# Or kill process using port 8000
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -ti:8000 | xargs kill -9
```

#### 4. Performance Issues
```bash
# Reduce frame resolution
"camera": {
  "frame_width": 320,
  "frame_height": 240
}

# Increase analysis interval
"cognitive": {
  "analysis_interval": 2.0
}
```

### System Logs
Check logs for detailed error information:
- **Main logs**: `logs/human_signal_ai.log`
- **Performance logs**: `logs/performance.log`
- **Error logs**: `logs/errors.log`

## 🧪 Testing

### Run System Tests
```bash
# Comprehensive system test
python test_system.py

# Test specific components
python -c "from src.utils.config import Config; print(Config().get('system.name'))"
```

### Test Camera Access
```bash
# Test camera without full system
python -c "
import cv2
cap = cv2.VideoCapture(0)
if cap.isOpened():
    ret, frame = cap.read()
    print('Camera test successful')
    cap.release()
else:
    print('Camera test failed')
"
```

## 📊 Performance Optimization

### For Better Performance
1. **Use GPU acceleration** if available
2. **Reduce frame resolution** for faster processing
3. **Increase analysis interval** for less CPU usage
4. **Close unnecessary applications** to free up resources

### Monitoring System Resources
- **CPU Usage**: Should stay below 80% during normal operation
- **Memory**: Monitor for memory leaks
- **Camera FPS**: Should maintain target FPS

## 🔒 Security Considerations

### Network Security
- **Default**: System runs on localhost only
- **Production**: Configure firewall and authentication
- **HTTPS**: Enable SSL for production deployments

### Data Privacy
- **Local Processing**: All analysis happens locally
- **No Cloud Upload**: Video data stays on your machine
- **Configurable Logging**: Control what gets logged

## 🚀 Advanced Usage

### Custom Models
- **Face Detection**: Modify confidence thresholds
- **Posture Analysis**: Adjust landmark detection parameters
- **Cognitive Analysis**: Customize state calculation algorithms

### API Integration
```bash
# Health check
curl http://localhost:8000/health

# Start monitoring
curl -X POST http://localhost:8000/start-monitoring

# Stop monitoring
curl -X POST http://localhost:8000/stop-monitoring
```

### WebSocket Connections
- **Cognitive States**: `/ws/cognitive-states`
- **Camera Feed**: `/ws/camera-feed`

## 📚 Next Steps

### Learning Resources
- **OpenCV Documentation**: Computer vision fundamentals
- **MediaPipe Guides**: Face and pose detection
- **FastAPI Tutorials**: Web framework usage

### Customization Ideas
- **Alert Systems**: Email, SMS, or Slack notifications
- **Data Export**: CSV, JSON, or database storage
- **Mobile App**: React Native or Flutter companion app
- **Machine Learning**: Custom cognitive state models

### Deployment Options
- **Local Development**: Current setup
- **Docker Container**: Containerized deployment
- **Cloud Deployment**: AWS, Azure, or Google Cloud
- **Edge Devices**: Raspberry Pi or similar

## 🆘 Getting Help

### Support Channels
- **Documentation**: Check this guide and code comments
- **Issues**: Report bugs with system information
- **Community**: Join developer forums and discussions

### Debug Information
When reporting issues, include:
- **System information**: OS, Python version, hardware
- **Error messages**: Full error traceback
- **Configuration**: Relevant config.json sections
- **Log files**: Recent log entries

---

## 🎯 Quick Reference

| Command | Purpose |
|---------|---------|
| `python run.py` | Start the system |
| `python test_system.py` | Test all components |
| `http://localhost:8000` | Access dashboard |
| `Ctrl+C` | Stop the system |

| File | Purpose |
|------|---------|
| `main.py` | Main application entry point |
| `config.json` | System configuration |
| `requirements.txt` | Python dependencies |
| `logs/` | System log files |

---

**Happy monitoring! 🧠✨**
